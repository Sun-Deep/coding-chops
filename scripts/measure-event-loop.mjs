#!/usr/bin/env node
/* global console, process */

// VR80's numbers: the event loop interview.
//
//   q1, q2  run each snippet in its own Node process and record what it prints,
//           in order, ten times.
//   zero    how long setTimeout(fn, 0) really waits on an idle Node process:
//           1,000 timers one after another, median and worst in ms.
//   starve  q3's shape: a timer for 0 ms, then a microtask that queues itself
//           again 10,000,000 times. How long the timer waited, eleven runs.
//
// Usage: node scripts/measure-event-loop.mjs [run]
// Writes curriculum/vertical/80-event-loop/runs/loop-<n>.json.
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import os from "node:os";

const N = process.argv[2] ?? "01";
const EP = "curriculum/vertical/80-event-loop";
const node = (src) => execFileSync(process.execPath, ["-e", src], { encoding: "utf8" });
const src = (f) => readFileSync(`${EP}/code/${f}`, "utf8");

const prints = (file) => {
  const outs = Array.from({ length: 10 }, () => node(src(file)).trim().split("\n"));
  const same = outs.every((o) => o.join() === outs[0].join());
  return { source: src(file), prints: outs[0], same_in_10_runs: same };
};

const zero = JSON.parse(
  node(`
const { performance } = require("node:perf_hooks");
const out = [];
let i = 0;
const next = () => {
  const t0 = performance.now();
  setTimeout(() => {
    out.push(performance.now() - t0);
    if (++i < 1000) next();
    else {
      out.sort((a, b) => a - b);
      console.log(JSON.stringify({ timers: out.length, median_ms: out[500], worst_ms: out[999] }));
    }
  }, 0);
};
next();
`),
);

const starveOnce = () =>
  JSON.parse(
    node(`
const { performance } = require("node:perf_hooks");
const t0 = performance.now();
let n = 0;
let microtasksDone = null;
setTimeout(() => {
  console.log(JSON.stringify({ timer_waited_ms: performance.now() - t0, microtasks_before_timer: n, microtasks_finished_ms: microtasksDone }));
}, 0);
function again() {
  if (++n < 10_000_000) queueMicrotask(again);
  else microtasksDone = performance.now() - t0;
}
queueMicrotask(again);
`),
  );
const starveRuns = Array.from({ length: 11 }, starveOnce);
const waits = starveRuns.map((r) => r.timer_waited_ms).sort((a, b) => a - b);

const out = {
  conditions: {
    node: process.version,
    machine: `${os.type()} ${os.arch()}, ${os.cpus()[0].model}`,
    date: new Date().toISOString().slice(0, 10),
    note: "Each snippet in a fresh Node process. Browsers follow the same task and microtask order.",
  },
  q1: prints("q1.js"),
  q2: prints("q2.js"),
  q3: { source: src("q3.js") },
  zero,
  starve: { runs: starveRuns, median_wait_ms: waits[5], fastest_ms: waits[0], slowest_ms: waits[10], microtasks: 10_000_000 },
};
out.checks = {
  q1_is_ADCB: out.q1.prints.join("") === "ADCB",
  q2_is_1423: out.q2.prints.join("") === "1423",
  timer_waits_for_every_microtask: starveRuns.every((r) => r.microtasks_before_timer === 10_000_000),
};
mkdirSync(`${EP}/runs`, { recursive: true });
writeFileSync(`${EP}/runs/loop-${N}.json`, JSON.stringify(out, null, 2) + "\n");
console.log(JSON.stringify({ q1: out.q1.prints, q2: out.q2.prints, zero, starve: out.starve, checks: out.checks }, null, 1));
