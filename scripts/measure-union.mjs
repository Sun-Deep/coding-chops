#!/usr/bin/env node
/* global console, process */

// UNION against UNION ALL on two ice cream carts' sales, on a fresh local
// PostgreSQL cluster, for VR92.
//
// Pip's cart and Mochi's cart sold five ice creams each. Both sold a vanilla
// for $3 and a chocolate for $3. The report selects only flavor and price, so
// to UNION those pairs are the same row twice and it keeps one of each.
//
// Cases:
//   union        the report as Pip wrote it: rows and total
//   union_all    the fix: rows and total
//   with_id      the same UNION with the sale id selected: no row is a copy,
//                so nothing is dropped. The reel's point is that UNION
//                compares the columns you select, not the sale.
//   within_one   UNION drops a copy inside one list too, not only across two
//   coupons      the case where UNION is right: one coupon per customer on
//                both carts' mailing lists
//   speed        a million rows a side, EXPLAIN ANALYZE of both, so any claim
//                that UNION ALL is cheaper is measured, not assumed
//
// Usage: node scripts/measure-union.mjs [run number]
// Writes curriculum/vertical/92-union-all/runs/union-<n>.json.
import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const bin = process.env.PG_BIN ?? "/opt/homebrew/opt/postgresql@15/bin";
const N = process.argv[2] ?? "01";
const DIR = "curriculum/vertical/92-union-all/runs";
const port = "5592";
const env = { ...process.env, LC_ALL: "C" };

const work = mkdtempSync("/tmp/vr92-");
const data = join(work, "data");
const tool = (name, args) => execFileSync(join(bin, name), args, { env, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
tool("initdb", ["-D", data, "-U", "postgres", "--auth=trust", "-E", "UTF8"]);
const options = [`-c listen_addresses=''`, `-c unix_socket_directories='${work}'`, `-p ${port}`].join(" ");
tool("pg_ctl", ["-D", data, "-w", "-o", options, "-l", join(work, "log"), "start"]);

const psql = (sql) => {
  const r = spawnSync(join(bin, "psql"), ["-X", "-h", work, "-p", port, "-U", "postgres", "-d", "postgres", "-tA", "-F", "|", "-v", "ON_ERROR_STOP=1"], {
    input: `${sql}\n`,
    env,
    encoding: "utf8",
    maxBuffer: 1 << 26,
  });
  if (r.status !== 0) throw new Error(r.stderr);
  return r.stdout.trim();
};
const rows = (sql) =>
  psql(sql)
    .split("\n")
    .filter(Boolean)
    .map((l) => l.split("|"));

export const PIP = [
  ["vanilla", 3],
  ["chocolate", 3],
  ["mango", 4],
  ["strawberry", 3],
  ["lemon", 3],
];
export const MOCHI = [
  ["vanilla", 3],
  ["pistachio", 4],
  ["chocolate", 3],
  ["coffee", 4],
  ["cherry", 3],
];

const values = (list) => list.map(([f, p], i) => `(${i + 1}, '${f}', ${p})`).join(", ");
psql(`
CREATE TABLE pip_cart (id int, flavor text, price int);
CREATE TABLE mochi_cart (id int, flavor text, price int);
INSERT INTO pip_cart VALUES ${values(PIP)};
INSERT INTO mochi_cart VALUES ${values(MOCHI)};
`);

export const UNION = `SELECT flavor, price FROM pip_cart
UNION
SELECT flavor, price FROM mochi_cart;`;
export const UNION_ALL = UNION.replace("UNION\n", "UNION ALL\n");
const total = (sql) => `SELECT count(*), sum(price) FROM (${sql.replace(/;$/, "")}) s;`;

const pair = (sql) => {
  const [[count, sum]] = rows(total(sql));
  return { sql, rows: Number(count), dollars: Number(sum), result: rows(sql).map(([f, p]) => [f, Number(p)]) };
};

const out = {
  postgres: psql("SHOW server_version;"),
  ranAt: new Date().toISOString(),
  pip: PIP,
  mochi: MOCHI,
  union: pair(UNION),
  union_all: pair(UNION_ALL),
};

const WITH_ID = `SELECT id, 'pip' AS cart, flavor, price FROM pip_cart
UNION
SELECT id, 'mochi', flavor, price FROM mochi_cart;`;
out.with_id = { sql: WITH_ID, rows: Number(rows(total(WITH_ID))[0][0]) };

psql(`INSERT INTO pip_cart VALUES (6, 'vanilla', 3);`);
const WITHIN = `SELECT flavor, price FROM pip_cart UNION SELECT flavor, price FROM pip_cart WHERE false;`;
out.within_one = {
  note: "a sixth sale added to Pip's cart only, a second vanilla at $3; UNION against an empty list still drops it",
  sql: WITHIN,
  pip_rows: Number(rows("SELECT count(*) FROM pip_cart;")[0][0]),
  rows: Number(rows(total(WITHIN))[0][0]),
};
psql(`DELETE FROM pip_cart WHERE id = 6;`);

psql(`
CREATE TABLE pip_list (email text);
CREATE TABLE mochi_list (email text);
INSERT INTO pip_list VALUES ('ana@example.com'), ('ben@example.com'), ('cy@example.com');
INSERT INTO mochi_list VALUES ('ana@example.com'), ('dee@example.com'), ('ben@example.com');
`);
const COUPON = (op) => `SELECT email FROM pip_list ${op} SELECT email FROM mochi_list`;
out.coupons = {
  note: "two regulars, ana and ben, are on both carts' lists",
  union: Number(rows(`SELECT count(*) FROM (${COUPON("UNION")}) s;`)[0][0]),
  union_all: Number(rows(`SELECT count(*) FROM (${COUPON("UNION ALL")}) s;`)[0][0]),
};

psql(`
CREATE TABLE big_a AS SELECT g AS id, (g % 50)::text AS flavor, (g % 7) AS price FROM generate_series(1, 1000000) g;
CREATE TABLE big_b AS SELECT g AS id, (g % 50)::text AS flavor, (g % 7) AS price FROM generate_series(1, 1000000) g;
ANALYZE;
`);
const plan = (op) => psql(`EXPLAIN (ANALYZE, COSTS OFF) SELECT id, flavor, price FROM big_a ${op} SELECT id, flavor, price FROM big_b;`);
const execMs = (p) => Number(/Execution Time: ([\d.]+) ms/.exec(p)[1]);
const best = (op) => {
  const runs = [];
  let last = "";
  for (let i = 0; i < 5; i++) {
    last = plan(op);
    runs.push(execMs(last));
  }
  return { runs_ms: runs, best_ms: Math.min(...runs), plan: last.split("\n") };
};
out.speed = {
  note: "a million rows a side, every row distinct (id selected), five EXPLAIN ANALYZE runs each, default work_mem",
  union: best("UNION"),
  union_all: best("UNION ALL"),
};

tool("pg_ctl", ["-D", data, "-w", "stop"]);
rmSync(work, { recursive: true, force: true });

mkdirSync(DIR, { recursive: true });
writeFileSync(join(DIR, `union-${N}.json`), `${JSON.stringify(out, null, 2)}\n`);
console.log(
  JSON.stringify(
    {
      union: [out.union.rows, out.union.dollars],
      union_all: [out.union_all.rows, out.union_all.dollars],
      with_id: out.with_id.rows,
      within_one: out.within_one,
      coupons: out.coupons,
      speed: [out.speed.union.best_ms, out.speed.union_all.best_ms],
    },
    null,
    1,
  ),
);
