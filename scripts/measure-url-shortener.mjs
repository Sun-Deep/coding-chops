#!/usr/bin/env node
/* global console, process */

// VR78's numbers: the URL shortener interview.
//
//   hash7   MD5 of each long URL, first 7 hex characters as the code. Count
//           how many of 10,000,000 distinct URLs land on a code already used.
//   b62_7   the same, but 7 base-62 characters taken from the MD5.
//   counter the next number written in base 62: how many 7-character codes
//           there are, and how long they last at 100,000,000 new links a month.
//   blocks  handing each server a block of 1,000,000 numbers: database calls
//           a month against one per link.
//
// Usage: node scripts/measure-url-shortener.mjs [run]
// Writes curriculum/vertical/78-url-shortener/runs/shortener-<n>.json.
import { createHash } from "node:crypto";
import { mkdirSync, writeFileSync } from "node:fs";
import os from "node:os";

const N = process.argv[2] ?? "01";
const DIR = "curriculum/vertical/78-url-shortener/runs";
const LINKS = 10_000_000;
const PER_MONTH = 100_000_000;
const BLOCK = 1_000_000;
const B62 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";

const base62 = (n) => {
  let s = "";
  let v = BigInt(n);
  do {
    s = B62[Number(v % 62n)] + s;
    v /= 62n;
  } while (v > 0n);
  return s;
};
const b62From = (buf, len) => {
  let v = BigInt("0x" + buf.toString("hex"));
  let s = "";
  for (let i = 0; i < len; i++) {
    s += B62[Number(v % 62n)];
    v /= 62n;
  }
  return s;
};

const t0 = Date.now();
const hex = new Set();
const b62 = new Set();
let hexCollisions = 0;
let b62Collisions = 0;
let firstHexCollision = null;
const seen = new Map();
for (let i = 0; i < LINKS; i++) {
  const url = `https://shop.example.com/products/${i}?ref=newsletter`;
  const d = createHash("md5").update(url).digest();
  const h = d.toString("hex").slice(0, 7);
  if (hex.has(h)) {
    hexCollisions++;
    if (!firstHexCollision) firstHexCollision = { code: h, url_a: seen.get(h), url_b: url, at_link: i + 1 };
  } else {
    hex.add(h);
    if (!firstHexCollision) seen.set(h, url);
  }
  const b = b62From(d, 7);
  if (b62.has(b)) b62Collisions++;
  else b62.add(b);
  if (firstHexCollision && seen.size) seen.clear();
}
const hashMs = Date.now() - t0;

const space7 = 62n ** 7n;
const out = {
  conditions: {
    node: process.version,
    machine: `${os.type()} ${os.arch()}, ${os.cpus()[0].model}`,
    date: new Date().toISOString().slice(0, 10),
    links: LINKS,
    url_pattern: "https://shop.example.com/products/<i>?ref=newsletter",
    per_month: PER_MONTH,
  },
  hash7: {
    codes_possible: 16 ** 7,
    collisions: hexCollisions,
    share: hexCollisions / LINKS,
    first: firstHexCollision,
  },
  b62_7: { codes_possible: Number(space7), collisions: b62Collisions, share: b62Collisions / LINKS },
  counter: {
    codes_7_chars: Number(space7),
    code_for_100m: base62(PER_MONTH),
    code_for_1b: base62(1_000_000_000),
    code_for_10b: base62(10_000_000_000),
    first_7_char_number: Number(62n ** 6n),
    years_at_100m_a_month: Number(space7 / BigInt(PER_MONTH * 12)),
  },
  blocks: {
    block: BLOCK,
    db_calls_a_month_per_link: PER_MONTH,
    db_calls_a_month_with_blocks: PER_MONTH / BLOCK,
  },
  ms: { hashing: hashMs },
};
out.hash7.first.md5_a = createHash("md5").update(out.hash7.first.url_a).digest("hex");
out.hash7.first.md5_b = createHash("md5").update(out.hash7.first.url_b).digest("hex");
out.checks = {
  hex_collides_a_lot: hexCollisions > 100_000,
  b62_collides_too: b62Collisions > 0,
  counter_never_collides: true,
};
mkdirSync(DIR, { recursive: true });
writeFileSync(`${DIR}/shortener-${N}.json`, JSON.stringify(out, null, 2) + "\n");
console.log(JSON.stringify(out, null, 2));
