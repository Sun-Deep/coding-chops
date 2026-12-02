#!/usr/bin/env node
/* global console, process */

// The Black Friday sale that put every shoe on half price, on a fresh local
// PostgreSQL cluster, for VR75. The WHERE says
//
//   category = 'shoes' OR category = 'bags' AND brand = 'Nike'
//
// and AND binds tighter than OR, so Postgres reads it as every shoe of every
// brand, or Nike bags. The plan prints the brackets where Postgres put them.
//
// Cases, in the order the story runs them:
//
//   wrong     the sale as typed
//   orders    41 orders placed for half-price shoes that weren't on sale
//   again     the bracketed sale run on top of the wrong one (rolled back)
//   restore   every price put back from last night's backup
//   right     the bracketed sale, once
//
// The catalogue is made up and seeded, so every run gives the same rows.
//
// Usage: node scripts/measure-half-price.mjs [run number]
// Writes curriculum/vertical/75-half-price/runs/sale-<n>.json.
import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import os, { tmpdir } from "node:os";
import { join } from "node:path";

const bin = process.env.PG_BIN ?? "/opt/homebrew/opt/postgresql@15/bin";
const N = process.argv[2] ?? "01";
const DIR = "curriculum/vertical/75-half-price/runs";
const PRODUCTS = 6000;
const ORDERS = 41;
// The shoe on screen: a Nike running shoe at $130.
const HERO = 1000;
const port = "5575";
const env = { ...process.env, LC_ALL: "C" };

const work = mkdtempSync(join(tmpdir(), "half-price-"));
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
  });
  if (r.status !== 0) throw new Error(r.stderr);
  return r.stdout.trim();
};
const lines = (s) => s.split("\n").filter(Boolean);
const tag = (s, word) => lines(s).find((l) => l.startsWith(word));
const one = (sql) => psql(sql).split("\n")[0];

const WRONG = "UPDATE products SET price = price * 0.5\nWHERE category = 'shoes' OR category = 'bags' AND brand = 'Nike';";
const RIGHT = "UPDATE products SET price = price * 0.5\nWHERE (category = 'shoes' OR category = 'bags') AND brand = 'Nike';";
const RESTORE = "UPDATE products p SET price = b.price\nFROM products_backup b\nWHERE p.id = b.id AND p.price <> b.price;";
const ON_SALE = "category IN ('shoes', 'bags') AND brand = 'Nike'";
const out = { conditions: {} };

try {
  out.conditions = {
    postgres: one("SHOW server_version"),
    machine: `${os.type()} ${os.arch()}, ${os.cpus()[0].model}`,
    date: new Date().toISOString().slice(0, 10),
    products: PRODUCTS,
    orders_placed_before_the_fix: ORDERS,
    note: "Made-up catalogue, seeded. products_backup is last night's copy.",
  };
  // Eight brands, five categories, a price that ends in .99 except the hero shoe.
  psql(`
    CREATE TABLE products (id int PRIMARY KEY, brand text, category text, price numeric(10,2));
    INSERT INTO products
      SELECT g,
        (ARRAY['Nike','Adidas','Puma','New Balance','Asics','Vans','Converse','Reebok'])[1 + (g * 7919) % 8],
        CASE WHEN (g * 104729) % 100 < 36 THEN 'shoes'
             WHEN (g * 104729) % 100 < 48 THEN 'bags'
             WHEN (g * 104729) % 100 < 72 THEN 'shirts'
             WHEN (g * 104729) % 100 < 88 THEN 'socks'
             ELSE 'hats' END,
        0
      FROM generate_series(1, ${PRODUCTS}) g;
    UPDATE products SET price = CASE category
      WHEN 'shoes' THEN 59.99 + 10 * ((id * 31) % 11)
      WHEN 'bags' THEN 34.99 + 5 * ((id * 17) % 9)
      WHEN 'shirts' THEN 19.99 + 5 * ((id * 13) % 5)
      WHEN 'socks' THEN 9.99 + 2 * ((id * 7) % 4)
      ELSE 24.99 + 5 * ((id * 11) % 3) END;
    UPDATE products SET brand = 'Nike', category = 'shoes', price = 130.00 WHERE id = ${HERO};
    CREATE TABLE products_backup AS SELECT * FROM products;
    CREATE TABLE orders (id serial PRIMARY KEY, product_id int, paid numeric(10,2));
    ANALYZE;`);

  const count = (where) => Number(one(`SELECT count(*) FROM products WHERE ${where}`));
  out.catalogue = {
    products: count("true"),
    shoes: count("category = 'shoes'"),
    nike_shoes: count("category = 'shoes' AND brand = 'Nike'"),
    nike_bags: count("category = 'bags' AND brand = 'Nike'"),
    other_brand_shoes: count("category = 'shoes' AND brand <> 'Nike'"),
    hero: { id: HERO, brand: "Nike", category: "shoes", price: one(`SELECT price FROM products WHERE id = ${HERO}`) },
  };

  // How Postgres reads the WHERE: the plan prints its brackets.
  out.plan = lines(psql(`EXPLAIN (COSTS OFF) ${WRONG}`));
  out.plan_right = lines(psql(`EXPLAIN (COSTS OFF) ${RIGHT}`));

  // The sale as typed.
  let r = psql(`${WRONG}\nSELECT price FROM products WHERE id = ${HERO};`);
  out.wrong = {
    query: WRONG,
    result: tag(r, "UPDATE"),
    hero_price: lines(r).at(-1),
    halved_other_brand_shoes: count("category = 'shoes' AND brand <> 'Nike' AND price < (SELECT b.price FROM products_backup b WHERE b.id = products.id)"),
    halved_nike_bags: count("category = 'bags' AND brand = 'Nike' AND price < (SELECT b.price FROM products_backup b WHERE b.id = products.id)"),
    halved_total: Number(one("SELECT count(*) FROM products p JOIN products_backup b USING (id) WHERE p.price <> b.price")),
    // What the shop shows now, a few rows of each kind, for the screen.
    sample: lines(
      psql(`SELECT p.id, p.brand, p.category, b.price, p.price FROM products p JOIN products_backup b USING (id)
        WHERE p.price <> b.price AND p.id IN (SELECT DISTINCT ON (brand, category) id FROM products
          WHERE category IN ('shoes', 'bags') ORDER BY brand, category, id)
        ORDER BY p.category DESC, p.id LIMIT 9;`),
    ).map((l) => {
      const [id, brand, category, was, now] = l.split("|");
      return { id: Number(id), brand, category, was, now };
    }),
  };

  // People buy the half-price shoes that were never on sale: one order for each
  // of the first 41 such shoes, at the price the shop now shows.
  psql(`INSERT INTO orders (product_id, paid)
    SELECT id, price FROM products WHERE category = 'shoes' AND brand <> 'Nike' ORDER BY (id * 2654435761::bigint) % 1000003 LIMIT ${ORDERS};`);
  out.orders = {
    list: lines(
      psql("SELECT o.id, p.brand, b.price, o.paid FROM orders o JOIN products p ON p.id = o.product_id JOIN products_backup b ON b.id = o.product_id ORDER BY o.id"),
    ).map((l) => {
      const [id, brand, was, paid] = l.split("|");
      return { id: Number(id), brand, was, paid };
    }),
    placed: Number(one("SELECT count(*) FROM orders")),
    paid: one("SELECT sum(o.paid) FROM orders o"),
    full_price: one("SELECT sum(b.price) FROM orders o JOIN products_backup b ON b.id = o.product_id"),
    lost: one("SELECT sum(b.price - o.paid) FROM orders o JOIN products_backup b ON b.id = o.product_id"),
  };

  // The trap: the bracketed sale run on top of the wrong one. Rolled back.
  r = psql(`BEGIN;\n${RIGHT}\nSELECT price FROM products WHERE id = ${HERO};\nROLLBACK;`);
  out.again = { query: RIGHT, result: tag(r, "UPDATE"), hero_price: lines(r).at(-2) };

  // Put every price back from last night's backup.
  r = psql(RESTORE);
  out.restore = {
    query: RESTORE,
    result: tag(r, "UPDATE"),
    differing_after: Number(one("SELECT count(*) FROM products p JOIN products_backup b USING (id) WHERE p.price <> b.price")),
  };

  // The sale, once, with brackets.
  r = psql(`${RIGHT}\nSELECT price FROM products WHERE id = ${HERO};`);
  out.right = {
    query: RIGHT,
    result: tag(r, "UPDATE"),
    hero_price: lines(r).at(-1),
    halved_off_sale: Number(one(`SELECT count(*) FROM products p JOIN products_backup b USING (id) WHERE p.price <> b.price AND NOT (${ON_SALE.replace(/category|brand/g, (c) => "p." + c)})`)),
    halved_on_sale: Number(one(`SELECT count(*) FROM products p JOIN products_backup b USING (id) WHERE p.price <> b.price AND ${ON_SALE.replace(/category|brand/g, (c) => "p." + c)}`)),
  };

  const n = (s) => Number(s.split(" ")[1]);
  out.checks = {
    wrong_halves_every_shoe_and_nike_bags: n(out.wrong.result) === out.catalogue.shoes + out.catalogue.nike_bags,
    wrong_halves_other_brands: out.wrong.halved_other_brand_shoes === out.catalogue.other_brand_shoes,
    plan_shows_and_inside_brackets: out.plan.some((l) => l.includes("OR ((category = 'bags'::text) AND (brand = 'Nike'::text))")),
    hero_halved: out.wrong.hero_price === "65.00",
    again_halves_twice: out.again.hero_price === "32.50",
    restore_puts_back_every_changed_row: out.restore.result === out.wrong.result && out.restore.differing_after === 0,
    right_halves_only_nike_shoes_and_bags:
      n(out.right.result) === out.catalogue.nike_shoes + out.catalogue.nike_bags && out.right.halved_off_sale === 0,
    hero_halved_once: out.right.hero_price === "65.00",
    orders_placed: out.orders.placed === ORDERS,
  };
} finally {
  tool("pg_ctl", ["-D", data, "-m", "immediate", "stop"]);
  rmSync(work, { recursive: true, force: true });
}

mkdirSync(DIR, { recursive: true });
writeFileSync(`${DIR}/sale-${N}.json`, JSON.stringify(out, null, 2) + "\n");
console.log(JSON.stringify(out, null, 2));
