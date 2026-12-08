#!/usr/bin/env node
/* global console, process */

// The sales report with an OR in its JOIN, on a fresh local PostgreSQL
// cluster, for VR85.
//
//   JOIN customers c ON o.customer_id = c.id OR o.email = c.email
//
// Guest orders have no customer_id, only an email, so Egg matches on either.
// With OR in the join condition Postgres has no single key to hash or to
// look up, so it plans a nested loop and tests every order against every
// customer. Split into two joins glued with UNION ALL, each half is a hash
// join on one key.
//
// Cases:
//   slow    the report as Egg wrote it, EXPLAIN ANALYZE once (it is the long one)
//   fast    the UNION ALL version, EXPLAIN ANALYZE, then timed five times
//   same    both return the same rows
//
// customers.email has no index, as in the story. With an index on it the OR
// join becomes an index probe per order (BitmapOr) and is fast; that case is
// measured too, as "indexed", so the reel does not claim more than it shows.
//
// The shop is made up and seeded, so every run gives the same rows.
//
// Usage: node scripts/measure-join-or.mjs [run number]
// Writes curriculum/vertical/85-join-or/runs/join-<n>.json and public/vr85/run.json.
import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import os from "node:os";
import { join } from "node:path";

const bin = process.env.PG_BIN ?? "/opt/homebrew/opt/postgresql@15/bin";
const N = process.argv[2] ?? "01";
const DIR = "curriculum/vertical/85-join-or/runs";
const ORDERS = 200000;
const CUSTOMERS = 50000;
const GUEST_EVERY = 10; // one order in ten is a guest checkout: email, no customer_id
const port = "5585";
const env = { ...process.env, LC_ALL: "C" };

// A short socket directory: macOS caps the socket path at 103 bytes.
const work = mkdtempSync("/tmp/vr85-");
const data = join(work, "data");
const tool = (name, args) => execFileSync(join(bin, name), args, { env, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
tool("initdb", ["-D", data, "-U", "postgres", "--auth=trust", "-E", "UTF8"]);
const options = [`-c listen_addresses=''`, `-c unix_socket_directories='${work}'`, `-p ${port}`].join(" ");
tool("pg_ctl", ["-D", data, "-w", "-o", options, "-l", join(work, "log"), "start"]);

const psql = (sql) => {
  const r = spawnSync(join(bin, "psql"), ["-X", "-h", work, "-p", port, "-U", "postgres", "-d", "postgres", "-tA", "-v", "ON_ERROR_STOP=1"], {
    input: `${sql}\n`,
    env,
    encoding: "utf8",
    maxBuffer: 1 << 26,
  });
  if (r.status !== 0) throw new Error(r.stderr);
  return r.stdout.trim();
};
const one = (sql) => psql(sql).split("\n")[0];

export const SLOW = `SELECT c.name, o.total
FROM orders o
JOIN customers c
  ON o.customer_id = c.id
  OR o.email = c.email;`;
export const FAST = `SELECT c.name, o.total
FROM orders o JOIN customers c
  ON o.customer_id = c.id
UNION ALL
SELECT c.name, o.total
FROM orders o JOIN customers c
  ON o.email = c.email
WHERE o.customer_id IS NULL;`;

const plan = (sql) => psql(`EXPLAIN (ANALYZE, TIMING OFF, COSTS OFF) ${sql}`);
const execMs = (p) => Number(/Execution Time: ([\d.]+) ms/.exec(p)[1]);
const timed = (sql) => {
  const out = psql(`\\timing on\n${sql.replace(/;$/, "")} \\g /dev/null`);
  return Number(/Time: ([\d.]+) ms/.exec(out)[1]);
};
const out = { conditions: {}, queries: { slow: SLOW, fast: FAST } };

try {
  out.conditions = {
    postgres: one("SHOW server_version"),
    machine: `${os.type()} ${os.arch()}, ${os.cpus()[0].model}`,
    date: new Date().toISOString().slice(0, 10),
    orders: ORDERS,
    customers: CUSTOMERS,
    guest_orders: ORDERS / GUEST_EVERY,
    settings: "fresh cluster, default settings, tables ANALYZEd, warm cache; customers.id is the primary key, customers.email has no index",
    note: "Made-up shop, seeded. Every tenth order is a guest checkout with an email and no customer_id.",
  };
  const shop = (orders, customers) => `
    DROP TABLE IF EXISTS orders, customers;
    CREATE TABLE customers (id int PRIMARY KEY, email text, name text);
    INSERT INTO customers SELECT g, 'c' || g || '@shop.test', 'Customer ' || g FROM generate_series(1, ${customers}) g;
    CREATE TABLE orders (id int PRIMARY KEY, customer_id int, email text, total numeric(10,2));
    INSERT INTO orders
      SELECT g,
        CASE WHEN g % ${GUEST_EVERY} = 0 THEN NULL ELSE 1 + (g * 7919) % ${customers} END,
        CASE WHEN g % ${GUEST_EVERY} = 0 THEN 'c' || (1 + (g * 31) % ${customers}) || '@shop.test' END,
        5 + (g::bigint * 104729) % 9500 / 100.0
      FROM generate_series(1, ${orders}) g;
    ANALYZE;`;
  const bare = (q) => q.replace(/;$/, "");

  // Same rows, checked row by row on a shop a tenth the size: the full-size slow query takes minutes.
  psql(shop(ORDERS / 10, CUSTOMERS / 10));
  const [a, b, d1, d2] = psql(`SELECT (SELECT count(*) FROM (${bare(SLOW)}) a), (SELECT count(*) FROM (${bare(FAST)}) b),
    (SELECT count(*) FROM ((${bare(SLOW)}) EXCEPT ALL (${bare(FAST)})) d1),
    (SELECT count(*) FROM ((${bare(FAST)}) EXCEPT ALL (${bare(SLOW)})) d2)`).split("|").map(Number);
  out.same_small = { orders: ORDERS / 10, customers: CUSTOMERS / 10, slow_rows: a, fast_rows: b, only_in_slow: d1, only_in_fast: d2 };
  console.log("same (small)", out.same_small);

  psql(shop(ORDERS, CUSTOMERS));
  const fastRows = Number(one(`SELECT count(*) FROM (${bare(FAST)}) b`));

  const fastPlan = plan(FAST);
  const runs = [1, 2, 3, 4, 5].map(() => timed(FAST));
  const sorted = [...runs].sort((a, b) => a - b);
  out.fast = { plan: fastPlan, explain_execution_ms: execMs(fastPlan), timed_ms: runs, median_ms: sorted[2], hash_joins: (fastPlan.match(/Hash Join/g) || []).length };
  console.log("fast", out.fast.median_ms, "ms");

  const t0 = Date.now();
  const slowPlan = plan(SLOW);
  writeFileSync(join(work, "..", "vr85-slow-plan.txt"), slowPlan);
  const removed = Number((/Rows Removed by Join Filter: (\d+)/.exec(slowPlan) ?? [0, NaN])[1]);
  const slowRows = Number((/Nested Loop \(actual rows=(\d+)/.exec(slowPlan) ?? [0, NaN])[1]);
  out.same = { slow_rows: slowRows, fast_rows: fastRows };
  out.slow = {
    plan: slowPlan,
    explain_execution_ms: execMs(slowPlan),
    wall_ms: Date.now() - t0,
    nested_loop: /Nested Loop/.test(slowPlan),
    join_filter: (/Join Filter: (.*)/.exec(slowPlan) ?? ["", ""])[1].trim(),
    rows_removed_by_join_filter: removed,
    rows_out: slowRows,
    pairs_tested: removed + slowRows,
  };
  out.pairs_expected = ORDERS * CUSTOMERS;
  out.speedup = Math.round(out.slow.explain_execution_ms / out.fast.median_ms);
  console.log("slow", out.slow.explain_execution_ms, "ms", "pairs", out.slow.pairs_tested);

  psql("CREATE INDEX customers_email ON customers (email); ANALYZE customers;");
  const indexedPlan = plan(SLOW);
  out.indexed = { note: "the same OR join after CREATE INDEX ON customers (email)", plan: indexedPlan, explain_execution_ms: execMs(indexedPlan), bitmap_or: /BitmapOr/.test(indexedPlan) };
  console.log("indexed", out.indexed.explain_execution_ms, "ms");
} finally {
  tool("pg_ctl", ["-D", data, "-m", "fast", "stop"]);
  rmSync(work, { recursive: true, force: true });
}

mkdirSync(DIR, { recursive: true });
writeFileSync(join(DIR, `join-${N}.json`), `${JSON.stringify(out, null, 2)}\n`);
mkdirSync("public/vr85", { recursive: true });
writeFileSync("public/vr85/run.json", `${JSON.stringify(out, null, 2)}\n`);
console.log("wrote", join(DIR, `join-${N}.json`));
