#!/usr/bin/env node
/* global console, process */

// VR79's numbers: the LRU cache interview.
//
//   trace   capacity 2: put(1,1) put(2,2) get(1) put(3,3) get(1) get(2), on the
//           first answer (get never moves the key) and the fixed one. Records
//           what each call returns and the Map's key order after it, oldest
//           first, which is the shelf the reel draws.
//   cost    nanoseconds per get on a full cache of 1,000 to 1,000,000 keys, for
//           the Map answer, the linked-list follow-up and an array that keeps
//           the order. Median of five rounds of random gets.
//
// Usage: node scripts/measure-lru-cache.mjs [run]
// Writes curriculum/vertical/79-lru-cache/runs/lru-<n>.json.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import os from "node:os";

const N = process.argv[2] ?? "01";
const EP = "curriculum/vertical/79-lru-cache";
const load = (file) => {
  const src = readFileSync(`${EP}/code/${file}`, "utf8");
  return { src, LRU: new Function(`${src}\nreturn LRUCache;`)() };
};
const IMPL = {
  first: load("lru-first.js"),
  map: load("lru.js"),
  list: load("lru-list.js"),
  array: load("lru-array.js"),
};

const OPS = [["put", 1, 1], ["put", 2, 2], ["get", 1], ["put", 3, 3], ["get", 1], ["get", 2]];
const trace = (LRU) => {
  const c = new LRU(2);
  return OPS.map(([op, k, v]) => {
    const before = [...c.map.keys()];
    const returned = op === "get" ? c.get(k) : (c.put(k, v), null);
    const after = [...c.map.keys()];
    const evicted = before.filter((x) => !after.includes(x));
    return { call: op === "get" ? `get(${k})` : `put(${k}, ${v})`, returned, order_oldest_first: after, evicted: evicted[0] ?? null };
  });
};

// A small seeded random so the rounds are repeatable.
let seed = 79;
const random = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);

const SIZES = [1_000, 10_000, 100_000, 1_000_000];
const nsPerGet = (LRU, size) => {
  const c = new LRU(size);
  for (let i = 0; i < size; i++) c.put(i, i);
  // Enough gets for a stable time, fewer where each one walks the array.
  const gets = LRU === IMPL.array.LRU ? Math.max(40, Math.round(4e7 / size / 10)) : 200_000;
  const keys = Array.from({ length: gets }, () => Math.floor(random() * size));
  const rounds = [];
  for (let r = 0; r < 5; r++) {
    let sink = 0;
    const t0 = process.hrtime.bigint();
    for (const k of keys) sink += c.get(k);
    const ns = Number(process.hrtime.bigint() - t0);
    if (sink < 0) throw new Error("a get missed");
    rounds.push(ns / gets);
  }
  rounds.sort((a, b) => a - b);
  return { gets_per_round: gets, ns_per_get: Math.round(rounds[2]) };
};

const cost = {};
for (const name of ["map", "list", "array"]) {
  cost[name] = {};
  for (const size of SIZES) cost[name][size] = nsPerGet(IMPL[name].LRU, size);
}

const out = {
  conditions: {
    node: process.version,
    machine: `${os.type()} ${os.arch()}, ${os.cpus()[0].model}`,
    date: new Date().toISOString().slice(0, 10),
    capacity_in_trace: 2,
    calls: OPS.map(([op, k, v]) => (op === "get" ? `get(${k})` : `put(${k}, ${v})`)),
    cost: "ns per get on a full cache, random existing keys, median of 5 rounds",
  },
  source: { first: IMPL.first.src, answer: IMPL.map.src },
  trace: { first: trace(IMPL.first.LRU), answer: trace(IMPL.map.LRU), list: null },
  cost,
};
// The linked-list version keeps its order in the list, not the Map, so trace what it returns.
{
  const c = new IMPL.list.LRU(2);
  out.trace.list = OPS.map(([op, k, v]) => (op === "get" ? c.get(k) : (c.put(k, v), null)));
}
const r = (t) => t.map((x) => x.returned);
out.checks = {
  first_evicts_1: out.trace.first[3].evicted === 1,
  first_get1_after_is_minus_1: out.trace.first[4].returned === -1,
  answer_evicts_2: out.trace.answer[3].evicted === 2,
  answer_returns: JSON.stringify(r(out.trace.answer)) === JSON.stringify([null, null, 1, null, 1, -1]),
  list_matches_answer: JSON.stringify(out.trace.list) === JSON.stringify(r(out.trace.answer)),
};
out.summary = {
  map_ns: SIZES.map((s) => cost.map[s].ns_per_get),
  list_ns: SIZES.map((s) => cost.list[s].ns_per_get),
  array_ns: SIZES.map((s) => cost.array[s].ns_per_get),
  array_over_map_at_1m: Math.round(cost.array[1_000_000].ns_per_get / cost.map[1_000_000].ns_per_get),
};
mkdirSync(`${EP}/runs`, { recursive: true });
writeFileSync(`${EP}/runs/lru-${N}.json`, JSON.stringify(out, null, 2) + "\n");
console.log(JSON.stringify({ trace: out.trace, checks: out.checks, summary: out.summary }, null, 1));
