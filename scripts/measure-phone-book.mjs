#!/usr/bin/env node
/* global console, process */

// A million-name phone book, read name by name and searched by halving, for VR88.
//
// Bean reads the book from the first name until he reaches the one the
// customer wants. Moose opens it in the middle, keeps the half the name must be
// in, and throws the other half off the counter. This run builds the book,
// counts how many names each of them looks at, records the first few halvings
// as the film shows them, and times both searches.
//
// The book: 1,000 surnames and 1,000 first names taken at even steps from the
// system name list (/usr/share/dict/propernames, 1,308 names), every
// "Surname, First" pair, sorted. 1,000,000 made-up names, no real people.
//
// Cases, in story order:
//   target   "Walter, Mary": names Bean reads before he finds it, looks Moose
//            needs, and each look (the middle name, which half is kept)
//   first    "Aaron, Aaron", the first name in the book: Bean's one look
//            against Moose's
//   timing   both searches on both names, median of 25 runs
//
// Usage: node scripts/measure-phone-book.mjs [run number]
// Writes curriculum/vertical/88-phone-book/runs/search-<n>.json and public/vr88/run.json.
import { execSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { cpus } from "node:os";

const N = process.argv[2] ?? "01";
const DIR = "curriculum/vertical/88-phone-book/runs";

const all = readFileSync("/usr/share/dict/propernames", "utf8")
  .split("\n")
  .map((s) => s.trim())
  .filter(Boolean);
const pick = (k) =>
  Array.from({ length: k }, (_, i) => all[Math.floor((i * all.length) / k)]);
const surnames = pick(1000);
const firsts = pick(1000);
const book = [];
for (const s of surnames) for (const f of firsts) book.push(`${s}, ${f}`);
book.sort();

const linear = (target) => {
  let looks = 0;
  for (const name of book) {
    looks += 1;
    if (name === target) return { looks };
  }
  return { looks, missing: true };
};

const binary = (target, record = false) => {
  let lo = 0;
  let hi = book.length - 1;
  let looks = 0;
  const steps = [];
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    looks += 1;
    const name = book[mid];
    const left = hi - lo + 1;
    if (name === target) {
      if (record) steps.push({ look: looks, mid, name, left, kept: "found" });
      return { looks, steps };
    }
    if (name < target) {
      if (record) steps.push({ look: looks, mid, name, left, kept: "after" });
      lo = mid + 1;
    } else {
      if (record) steps.push({ look: looks, mid, name, left, kept: "before" });
      hi = mid - 1;
    }
  }
  return { looks, steps, missing: true };
};

const median = (fn, runs = 25) => {
  const t = [];
  for (let i = 0; i < runs; i++) {
    const a = process.hrtime.bigint();
    fn();
    t.push(Number(process.hrtime.bigint() - a) / 1e6);
  }
  t.sort((x, y) => x - y);
  return t[Math.floor(runs / 2)];
};

const TARGET = "Walter, Mary";
const FIRST = book[0];
const target = {
  name: TARGET,
  index: book.indexOf(TARGET),
  linear: linear(TARGET),
  binary: binary(TARGET, true),
};
const first = {
  name: FIRST,
  index: 0,
  linear: linear(FIRST),
  binary: binary(FIRST, true),
};
if (target.linear.missing || target.binary.missing)
  throw new Error("target not in the book");

const timing = {
  runs: 25,
  unit: "ms",
  linearTarget: median(() => linear(TARGET)),
  binaryTarget: median(() => binary(TARGET)),
  linearFirst: median(() => linear(FIRST)),
  binaryFirst: median(() => binary(FIRST)),
};

const run = {
  run: N,
  measured: new Date().toISOString().slice(0, 10),
  machine: {
    cpu: cpus()[0].model,
    node: process.version,
    os: execSync("sw_vers -productVersion").toString().trim(),
  },
  book: {
    names: book.length,
    source:
      "/usr/share/dict/propernames, 1,000 surnames x 1,000 first names at even steps",
    firstName: book[0],
    lastName: book[book.length - 1],
    middleName: book[(book.length - 1) >> 1],
  },
  target,
  first,
  timing,
};
mkdirSync(DIR, { recursive: true });
mkdirSync("public/vr88", { recursive: true });
writeFileSync(`${DIR}/search-${N}.json`, JSON.stringify(run, null, 2) + "\n");
writeFileSync("public/vr88/run.json", JSON.stringify(run, null, 2) + "\n");
console.log(
  JSON.stringify(
    {
      names: book.length,
      target: {
        index: target.index,
        linear: target.linear.looks,
        binary: target.binary.looks,
      },
      first: { linear: first.linear.looks, binary: first.binary.looks },
      firstSteps: target.binary.steps
        .slice(0, 6)
        .map((s) => `${s.name} -> ${s.kept} (${s.left})`),
      timing,
    },
    null,
    1,
  ),
);
