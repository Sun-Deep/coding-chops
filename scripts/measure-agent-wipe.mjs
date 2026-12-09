#!/usr/bin/env node
/* global console, process */

// The AI agent that cleaned up the test data on production, for VR86.
//
// Egg asks her coding agent to clear out the test users. The agent connects
// with the DATABASE_URL in her .env, which points at production, as the
// table owner, and runs
//
//   TRUNCATE users CASCADE;
//
// which empties users and, through the foreign key, every order. This run
// times that, restores last night's pg_dump to see what comes back and what
// doesn't, and then gives the agent its own role that can only read, so the
// same command fails.
//
// Cases, in story order:
//   wipe      the agent's TRUNCATE as the owner: rows before and after, time
//   meant     what "clear the test users" should have been: the DELETE it
//             should have run, on a copy
//   restore   last night's pg_dump into a fresh database: time, rows back,
//             rows lost (everything since the backup)
//   readonly  a role with SELECT only: the same TRUNCATE and a DELETE, and
//             the exact errors
//
// The shop is made up and seeded. The backup runs, then a day's signups and
// orders are added, so "since the backup" is real rows, not a guess.
//
// Usage: node scripts/measure-agent-wipe.mjs [run number]
// Writes curriculum/vertical/86-agent-wipe/runs/wipe-<n>.json and public/vr86/run.json.
import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import { join } from "node:path";

const bin = process.env.PG_BIN ?? "/opt/homebrew/opt/postgresql@15/bin";
const N = process.argv[2] ?? "01";
const DIR = "curriculum/vertical/86-agent-wipe/runs";
const USERS = 50000;
const ORDERS = 200000;
const TEST_USERS = 37; // what she asked it to clear
const DAY_SIGNUPS = 412; // after last night's backup
const DAY_ORDERS = 1834;
const port = "5586";
const env = { ...process.env, LC_ALL: "C" };

const work = mkdtempSync("/tmp/vr86-");
const data = join(work, "data");
const tool = (name, args) =>
  execFileSync(join(bin, name), args, {
    env,
    encoding: "utf8",
    stdio: ["pipe", "pipe", "pipe"],
  });
tool("initdb", ["-D", data, "-U", "postgres", "--auth=trust", "-E", "UTF8"]);
const options = [
  `-c listen_addresses=''`,
  `-c unix_socket_directories='${work}'`,
  `-p ${port}`,
].join(" ");
tool("pg_ctl", [
  "-D",
  data,
  "-w",
  "-o",
  options,
  "-l",
  join(work, "log"),
  "start",
]);

const psql = (
  sql,
  { db = "shop", user = "postgres", allowError = false } = {},
) => {
  const r = spawnSync(
    join(bin, "psql"),
    [
      "-X",
      "-h",
      work,
      "-p",
      port,
      "-U",
      user,
      "-d",
      db,
      "-tA",
      "-v",
      "ON_ERROR_STOP=1",
    ],
    {
      input: `${sql}\n`,
      env,
      encoding: "utf8",
    },
  );
  if (r.status !== 0 && !allowError) throw new Error(r.stderr);
  return { out: r.stdout.trim(), err: r.stderr.trim(), status: r.status };
};
const q = (sql, opts) => psql(sql, opts).out;
const timed = (sql, opts) => {
  const r = psql(`\\timing on\n${sql}`, opts);
  return { ...r, ms: Number((/Time: ([\d.]+) ms/.exec(r.out) ?? [0, NaN])[1]) };
};
const counts = (db = "shop") => {
  const [users, orders] = q(
    "SELECT (SELECT count(*) FROM users), (SELECT count(*) FROM orders)",
    { db },
  )
    .split("|")
    .map(Number);
  return { users, orders };
};

const SHOP = `
  CREATE TABLE users (id int PRIMARY KEY, email text NOT NULL, name text NOT NULL, created_at timestamptz NOT NULL);
  CREATE TABLE orders (id int PRIMARY KEY, user_id int NOT NULL REFERENCES users(id), total numeric(10,2) NOT NULL, created_at timestamptz NOT NULL);`;
const out = { conditions: {}, story: {} };

try {
  const server = q("SHOW server_version", { db: "postgres" });
  q("CREATE DATABASE shop", { db: "postgres" });
  q(SHOP);
  // Real customers, then the test accounts she made last week, then their orders.
  q(`
    INSERT INTO users SELECT g, 'customer' || g || '@mail.example', 'Customer ' || g, timestamptz '2026-01-01' + (g || ' minutes')::interval FROM generate_series(1, ${USERS - TEST_USERS}) g;
    INSERT INTO users SELECT g, 'qa' || g || '@test.example', 'Test ' || g, timestamptz '2026-12-01' + (g || ' minutes')::interval FROM generate_series(${USERS - TEST_USERS + 1}, ${USERS}) g;
    INSERT INTO orders SELECT g, 1 + (g * 7919) % ${USERS - TEST_USERS}, 5 + (g::bigint * 104729) % 9500 / 100.0, timestamptz '2026-02-01' + (g || ' minutes')::interval FROM generate_series(1, ${ORDERS}) g;
    ANALYZE;`);

  // Last night's backup.
  const dump = join(work, "nightly.dump");
  const t0 = Date.now();
  tool("pg_dump", [
    "-h",
    work,
    "-p",
    port,
    "-U",
    "postgres",
    "-Fc",
    "-f",
    dump,
    "shop",
  ]);
  const dumpMs = Date.now() - t0;

  // Today, after the backup: new customers and their orders.
  q(`
    INSERT INTO users SELECT ${USERS} + g, 'new' || g || '@mail.example', 'New customer ' || g, timestamptz '2026-12-09 02:00' + (g || ' minutes')::interval FROM generate_series(1, ${DAY_SIGNUPS}) g;
    INSERT INTO orders SELECT ${ORDERS} + g, CASE WHEN v > ${USERS - TEST_USERS} THEN v + ${TEST_USERS} ELSE v END, 5 + (g::bigint * 104729) % 9500 / 100.0, timestamptz '2026-12-09 02:00' + (g || ' seconds')::interval
      FROM generate_series(1, ${DAY_ORDERS}) g, LATERAL (SELECT 1 + (g * 31) % (${USERS - TEST_USERS + DAY_SIGNUPS}) AS v) pick;
    ANALYZE;`);
  const before = counts();

  // What she meant, on a copy: only the test accounts.
  q("CREATE DATABASE shop_copy TEMPLATE shop", { db: "postgres" });
  const meant = timed("DELETE FROM users WHERE email LIKE '%@test.example';", {
    db: "shop_copy",
  });
  const meantRows = Number((/DELETE (\d+)/.exec(meant.out) ?? [0, NaN])[1]);
  const afterMeant = counts("shop_copy");

  // The agent's command, as the owner, on production.
  const wipe = timed("TRUNCATE users CASCADE;");
  const after = counts();

  // Restore last night's dump into a fresh database.
  q("CREATE DATABASE shop_restored", { db: "postgres" });
  const t1 = Date.now();
  tool("pg_restore", [
    "-h",
    work,
    "-p",
    port,
    "-U",
    "postgres",
    "-d",
    "shop_restored",
    dump,
  ]);
  const restoreMs = Date.now() - t1;
  const restored = counts("shop_restored");

  // The fix: the agent gets its own role that can only read.
  q(
    `
    CREATE ROLE agent LOGIN;
    GRANT CONNECT ON DATABASE shop_restored TO agent;
    GRANT USAGE ON SCHEMA public TO agent;
    GRANT SELECT ON ALL TABLES IN SCHEMA public TO agent;`,
    { db: "shop_restored" },
  );
  const roTruncate = psql("TRUNCATE users CASCADE;", {
    db: "shop_restored",
    user: "agent",
    allowError: true,
  });
  const roDelete = psql(
    "DELETE FROM users WHERE email LIKE '%@test.example';",
    { db: "shop_restored", user: "agent", allowError: true },
  );
  const roSelect = q(
    "SELECT count(*) FROM users WHERE email LIKE '%@test.example';",
    { db: "shop_restored", user: "agent" },
  );
  const stillThere = counts("shop_restored");

  out.conditions = {
    postgres: server,
    machine: `${os.type()} ${os.arch()}, ${os.cpus()[0].model}`,
    date: new Date().toISOString().slice(0, 10),
    settings:
      "fresh local cluster, default settings; the agent connects as the database owner in the wipe case",
    note: "Made-up shop, seeded. Last night's backup is a pg_dump -Fc taken before today's signups and orders were added.",
  };
  out.story = {
    test_users: TEST_USERS,
    signups_since_backup: DAY_SIGNUPS,
    orders_since_backup: DAY_ORDERS,
  };
  out.before = before;
  out.meant = {
    sql: "DELETE FROM users WHERE email LIKE '%@test.example';",
    result: meant.out.split("\n").find((l) => l.startsWith("DELETE")),
    rows: meantRows,
    ms: meant.ms,
    after: afterMeant,
  };
  out.wipe = {
    sql: "TRUNCATE users CASCADE;",
    result: wipe.out.split("\n").find((l) => l.startsWith("TRUNCATE")),
    notice: wipe.err,
    ms: wipe.ms,
    after,
  };
  out.backup = { dump_ms: dumpMs };
  out.restore = {
    ms: restoreMs,
    rows: restored,
    lost: {
      users: before.users - restored.users,
      orders: before.orders - restored.orders,
    },
  };
  out.readonly = {
    truncate: { status: roTruncate.status, error: roTruncate.err },
    delete: { status: roDelete.status, error: roDelete.err },
    select_test_users: Number(roSelect),
    rows_after: stillThere,
  };
  console.log(
    JSON.stringify(
      {
        before,
        meant: out.meant.rows,
        wipe: out.wipe,
        restore: out.restore,
        readonly: out.readonly,
      },
      null,
      1,
    ),
  );
} finally {
  tool("pg_ctl", ["-D", data, "-m", "fast", "stop"]);
  rmSync(work, { recursive: true, force: true });
}

mkdirSync(DIR, { recursive: true });
writeFileSync(join(DIR, `wipe-${N}.json`), `${JSON.stringify(out, null, 2)}\n`);
mkdirSync("public/vr86", { recursive: true });
writeFileSync("public/vr86/run.json", `${JSON.stringify(out, null, 2)}\n`);
console.log("wrote", join(DIR, `wipe-${N}.json`));
