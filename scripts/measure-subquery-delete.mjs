#!/usr/bin/env node
/* global console, process */

// The subquery that deletes every row, on a fresh local PostgreSQL cluster,
// for VR73. banned_users has an `id` column and no `user_id`, so the
// unqualified `user_id` inside the subquery is read from the outer table,
// orders, and the condition holds for every order.
//
// Every DELETE runs inside BEGIN and is rolled back, so each case starts from
// the same million rows.
//
//   empty      the nightly job's line while banned_users is empty
//   banned     the same line after twelve users are banned
//   alone      the inner query run on its own
//   qualified  the inner query with a table alias: the wrong column, the
//              column Postgres's hint offers, then the right one
//
// Usage: node scripts/measure-subquery-delete.mjs [run number]
// Writes curriculum/vertical/73-banned-orders/runs/subquery-<n>.json.
import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import os, { tmpdir } from "node:os";
import { join } from "node:path";

const bin = process.env.PG_BIN ?? "/opt/homebrew/opt/postgresql@15/bin";
const N = process.argv[2] ?? "01";
const DIR = "curriculum/vertical/73-banned-orders/runs";
const ROWS = 1_000_000;
const USERS = 50_000;
const BANNED = [101, 2026, 3141, 4404, 7777, 9001, 12345, 18000, 23456, 31337, 40404, 49999];
const port = "5573";
const env = { ...process.env, LC_ALL: "C" };

const work = mkdtempSync(join(tmpdir(), "subquery-"));
const data = join(work, "data");
const tool = (name, args) => execFileSync(join(bin, name), args, { env, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
tool("initdb", ["-D", data, "-U", "postgres", "--auth=trust", "-E", "UTF8"]);
const options = [`-c listen_addresses=''`, `-c unix_socket_directories='${work}'`, `-p ${port}`].join(" ");
tool("pg_ctl", ["-D", data, "-w", "-o", options, "-l", join(work, "log"), "start"]);

/** A psql script in one session, the way it would be typed, with timing on. */
const psql = (sql) => {
  const r = spawnSync(join(bin, "psql"), ["-X", "-h", work, "-p", port, "-U", "postgres", "-d", "postgres", "-tA"], {
    input: `\\timing on\n${sql}\n`,
    env,
    encoding: "utf8",
  });
  return { out: r.stdout.replace(/^Timing is (on|off)\.\n?/gm, "").trim(), err: r.stderr.trim() };
};
const lines = (s) => s.split("\n").filter(Boolean);
const ms = (s) => lines(s).filter((l) => l.startsWith("Time:")).map((l) => Number(l.match(/Time: ([\d.]+)/)[1]));
const tags = (s) => lines(s).filter((l) => /^(DELETE|ROLLBACK|BEGIN)\b/.test(l));
const numbers = (s) => lines(s).filter((l) => /^\d+$/.test(l)).map(Number);

const JOB = "DELETE FROM orders WHERE user_id IN (SELECT user_id FROM banned_users);";
const out = { conditions: {} };

try {
  out.conditions = {
    postgres: psql("SHOW server_version").out.split("\n")[0],
    machine: `${os.type()} ${os.arch()}, ${os.cpus()[0].model}`,
    date: new Date().toISOString().slice(0, 10),
    orders: ROWS,
    users: USERS,
    banned: BANNED.length,
    banned_ids: BANNED,
    user_id_of_order: `(id % ${USERS}) + 1`,
    note: "Made-up tables. Every DELETE runs inside BEGIN and is rolled back.",
  };
  psql(`
    CREATE TABLE orders AS
      SELECT g AS id, (g % ${USERS}) + 1 AS user_id, round((g % 9000) / 100.0 + 5, 2) AS total
      FROM generate_series(1, ${ROWS}) g;
    ALTER TABLE orders ADD PRIMARY KEY (id);
    CREATE INDEX ON orders (user_id);
    CREATE TABLE banned_users (id int PRIMARY KEY, reason text);
    ANALYZE;`);
  out.tables = {
    orders: psql("SELECT string_agg(column_name, ', ' ORDER BY ordinal_position) FROM information_schema.columns WHERE table_name = 'orders'").out.split("\n")[0],
    banned_users: psql("SELECT string_agg(column_name, ', ' ORDER BY ordinal_position) FROM information_schema.columns WHERE table_name = 'banned_users'").out.split("\n")[0],
  };

  // The nightly job while nobody is banned.
  let r = psql(`BEGIN;\n${JOB}\nROLLBACK;`);
  out.empty = { query: JOB, banned_rows: 0, result: tags(r.out)[1], ms: ms(r.out)[1] };

  psql(`INSERT INTO banned_users SELECT unnest(ARRAY[${BANNED}]), 'chargeback fraud';`);

  // The same line after twelve bans.
  r = psql(`SELECT count(*) FROM orders;\nBEGIN;\n${JOB}\nSELECT count(*) FROM orders;\nROLLBACK;\nSELECT count(*) FROM orders;`);
  const counts = numbers(r.out);
  out.banned = {
    query: JOB,
    banned_rows: BANNED.length,
    result: tags(r.out).find((t) => t.startsWith("DELETE")),
    ms: ms(r.out)[2],
    orders_before: counts[0],
    orders_inside_transaction_after: counts[1],
    orders_after_rollback: counts[2],
  };

  // How Postgres reads it: the plan names orders.user_id inside the subquery.
  out.plan = psql(`EXPLAIN (VERBOSE, COSTS OFF) ${JOB}`).out.split("\n");

  // The inner query on its own.
  r = psql("SELECT user_id FROM banned_users;");
  out.alone = { query: "SELECT user_id FROM banned_users;", error: r.err };

  // With an alias on every column.
  const wrong = "DELETE FROM orders o WHERE o.user_id IN (SELECT b.user_id FROM banned_users b);";
  r = psql(`BEGIN;\n${wrong}\nROLLBACK;`);
  out.qualified_wrong = { query: wrong, error: r.err };
  // Taking the hint Postgres gives for that error.
  const hint = "DELETE FROM orders o WHERE o.user_id IN (SELECT o.user_id FROM banned_users b);";
  r = psql(`BEGIN;\n${hint}\nROLLBACK;`);
  out.took_the_hint = { query: hint, result: tags(r.out).find((t) => t.startsWith("DELETE")), ms: ms(r.out)[1] };
  const right = "DELETE FROM orders o WHERE o.user_id IN (SELECT b.id FROM banned_users b);";
  r = psql(`SELECT count(*) FROM orders WHERE user_id IN (${BANNED});\nBEGIN;\n${right}\nROLLBACK;`);
  out.qualified_right = {
    query: right,
    orders_by_banned_users: numbers(r.out)[0],
    result: tags(r.out).find((t) => t.startsWith("DELETE")),
    ms: ms(r.out)[2],
  };

  out.checks = {
    empty_list_deletes_nothing: out.empty.result === "DELETE 0",
    twelve_bans_delete_every_order: out.banned.result === `DELETE ${ROWS}`,
    rollback_brings_them_back: out.banned.orders_after_rollback === ROWS,
    inner_query_fails_alone: /column "user_id" does not exist/.test(out.alone.error),
    alias_turns_it_into_an_error: /column b\.user_id does not exist/.test(out.qualified_wrong.error),
    the_hint_deletes_every_order: out.took_the_hint.result === `DELETE ${ROWS}`,
    right_query_deletes_only_banned: out.qualified_right.result === `DELETE ${out.qualified_right.orders_by_banned_users}`,
  };
} finally {
  tool("pg_ctl", ["-D", data, "-m", "immediate", "stop"]);
  rmSync(work, { recursive: true, force: true });
}

mkdirSync(DIR, { recursive: true });
writeFileSync(`${DIR}/subquery-${N}.json`, JSON.stringify(out, null, 2) + "\n");
console.log(JSON.stringify(out, null, 2));
