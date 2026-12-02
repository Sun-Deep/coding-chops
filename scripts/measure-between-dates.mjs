#!/usr/bin/env node
/* global console, process */

// November's revenue report with BETWEEN, on a fresh local PostgreSQL cluster,
// for VR76. `created_at` is a timestamp, so '2026-11-30' means 2026-11-30
// 00:00:00 and BETWEEN stops at the first instant of 30 November: Cyber
// Monday's orders are all left out. Ending at '23:59:59' still leaves out
// everything in the last second, because the timestamps carry microseconds.
// The half-open range, >= 1 November and < 1 December, has no last second.
//
// The orders are made up and seeded: about 300 a day, Black Friday (27 Nov)
// and Cyber Monday (30 Nov) much busier, and Cyber Monday's deal ends at
// midnight, so its last minute is a rush.
//
// Usage: node scripts/measure-between-dates.mjs [run number]
// Writes curriculum/vertical/76-between-dates/runs/report-<n>.json.
import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import os, { tmpdir } from "node:os";
import { join } from "node:path";

const bin = process.env.PG_BIN ?? "/opt/homebrew/opt/postgresql@15/bin";
const N = process.argv[2] ?? "01";
const DIR = "curriculum/vertical/76-between-dates/runs";
const port = "5576";
const env = { ...process.env, LC_ALL: "C", TZ: "UTC" };

const work = mkdtempSync(join(tmpdir(), "between-"));
const data = join(work, "data");
const tool = (name, args) => execFileSync(join(bin, name), args, { env, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
tool("initdb", ["-D", data, "-U", "postgres", "--auth=trust", "-E", "UTF8"]);
const options = [`-c listen_addresses=''`, `-c unix_socket_directories='${work}'`, `-p ${port}`, `-c timezone=UTC`].join(" ");
tool("pg_ctl", ["-D", data, "-w", "-o", options, "-l", join(work, "log"), "start"]);

const psql = (sql) => {
  const r = spawnSync(join(bin, "psql"), ["-X", "-h", work, "-p", port, "-U", "postgres", "-d", "postgres", "-tA", "-v", "ON_ERROR_STOP=1"], {
    input: `${sql}\n`,
    env,
    encoding: "utf8",
  });
  if (r.status !== 0) throw new Error(r.stderr);
  return r.stdout.trim();
};
const one = (sql) => psql(sql).split("\n")[0];
const row = (sql) => one(sql).split("|");

const Q = {
  between: "SELECT count(*), sum(total) FROM orders\nWHERE created_at BETWEEN '2026-11-01' AND '2026-11-30';",
  lastSecond: "SELECT count(*), sum(total) FROM orders\nWHERE created_at BETWEEN '2026-11-01' AND '2026-11-30 23:59:59';",
  halfOpen: "SELECT count(*), sum(total) FROM orders\nWHERE created_at >= '2026-11-01' AND created_at < '2026-12-01';",
};
const out = { conditions: {} };

try {
  out.conditions = {
    postgres: one("SHOW server_version"),
    machine: `${os.type()} ${os.arch()}, ${os.cpus()[0].model}`,
    date: new Date().toISOString().slice(0, 10),
    column: "created_at timestamp (microseconds), UTC",
    note: "Made-up orders, seeded with setseed(0.76).",
  };
  // Orders per day: 300 on an ordinary day, 2,400 on Black Friday, 3,200 on
  // Cyber Monday, plus 900 in Cyber Monday's last minute, before the deal ends.
  psql(`
    SELECT setseed(0.76);
    CREATE TABLE orders (id serial PRIMARY KEY, created_at timestamp NOT NULL, total numeric(10,2) NOT NULL);
    INSERT INTO orders (created_at, total)
      SELECT d + random() * interval '1 day', round((20 + random() * 140)::numeric, 2)
      FROM generate_series(date '2026-11-01', date '2026-11-30', interval '1 day') d,
           LATERAL generate_series(1, CASE d::date WHEN date '2026-11-27' THEN 2400 WHEN date '2026-11-30' THEN 3200 ELSE 300 END)
      ORDER BY 1;
    INSERT INTO orders (created_at, total)
      SELECT timestamp '2026-11-30 23:59:00' + random() * interval '1 minute', round((20 + random() * 140)::numeric, 2)
      FROM generate_series(1, 900) ORDER BY 1;
    -- Two December orders, so the end of the range is tested from both sides.
    INSERT INTO orders (created_at, total) VALUES ('2026-12-01 00:00:00.000412', 48.20), ('2026-12-01 00:00:03.18', 99.00);
    CREATE INDEX ON orders (created_at);
    ANALYZE;`);

  const pair = (sql) => {
    const [count, sum] = row(sql);
    return { count: Number(count), sum };
  };
  out.november = pair("SELECT count(*), sum(total) FROM orders WHERE created_at >= '2026-11-01' AND created_at < '2026-12-01'");
  out.cyber_monday = pair("SELECT count(*), sum(total) FROM orders WHERE created_at >= '2026-11-30' AND created_at < '2026-12-01'");
  out.black_friday = pair("SELECT count(*), sum(total) FROM orders WHERE created_at >= '2026-11-27' AND created_at < '2026-11-28'");
  out.last_second = pair("SELECT count(*), sum(total) FROM orders WHERE created_at > '2026-11-30 23:59:59' AND created_at < '2026-12-01'");
  out.last_second_sample = psql("SELECT created_at FROM orders WHERE created_at > '2026-11-30 23:59:59' AND created_at < '2026-12-01' ORDER BY created_at LIMIT 20").split("\n");
  out.cyber_monday_per_hour = psql("SELECT h, count(o.id) FROM generate_series(0, 23) h LEFT JOIN orders o ON o.created_at >= '2026-11-30' AND o.created_at < '2026-12-01' AND extract(hour FROM o.created_at) = h GROUP BY h ORDER BY h")
    .split("\n")
    .map((l) => Number(l.split("|")[1]));
  out.december_orders = psql("SELECT created_at FROM orders WHERE created_at >= '2026-12-01' ORDER BY 1").split("\n");
  out.first_of_cyber_monday = one("SELECT min(created_at) FROM orders WHERE created_at >= '2026-11-30'");
  out.literal = one("SELECT '2026-11-30'::timestamp");
  out.per_day = psql("SELECT extract(day FROM created_at)::int, round(sum(total)) FROM orders WHERE created_at < '2026-12-01' GROUP BY 1 ORDER BY 1")
    .split("\n")
    .map((l) => Number(l.split("|")[1]));

  out.between = { query: Q.between, ...pair(Q.between) };
  out.between_235959 = { query: Q.lastSecond, ...pair(Q.lastSecond) };
  out.half_open = { query: Q.halfOpen, ...pair(Q.halfOpen) };
  out.missing_from_between = {
    count: out.half_open.count - out.between.count,
    sum: (Number(out.half_open.sum) - Number(out.between.sum)).toFixed(2),
  };

  out.checks = {
    literal_is_midnight: out.literal === "2026-11-30 00:00:00",
    between_leaves_out_cyber_monday: out.missing_from_between.count === out.cyber_monday.count,
    between_235959_misses_the_last_second: out.half_open.count - out.between_235959.count === out.last_second.count && out.last_second.count > 0,
    half_open_is_all_november: out.half_open.count === out.november.count,
    december_left_out: Number(one("SELECT count(*) FROM orders")) === out.november.count + 2,
  };
} finally {
  tool("pg_ctl", ["-D", data, "-m", "immediate", "stop"]);
  rmSync(work, { recursive: true, force: true });
}

mkdirSync(DIR, { recursive: true });
writeFileSync(`${DIR}/report-${N}.json`, JSON.stringify(out, null, 2) + "\n");
console.log(JSON.stringify(out, null, 2));
