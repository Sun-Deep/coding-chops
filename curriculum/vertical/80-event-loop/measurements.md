# Measurements

From `runs/loop-01.json`: `scripts/measure-event-loop.mjs`, 6 Dec 2026, Node 22.14.0, Apple M5 Pro. Each snippet ran in a fresh Node process.

| What | Result | On screen |
| --- | --- | --- |
| `code/q1.js`, ten runs | A, D, C, B every time | round 1's console |
| `code/q2.js`, ten runs | 1, 4, 2, 3 every time | round 2's console |
| 1,000 `setTimeout(fn, 0)`, one after another, idle process | median 1.27 ms, worst 1.48 ms | "1.3 ms" on the ruler |
| a 0 ms timer, then 10,000,000 chained `queueMicrotask` calls, eleven runs | the timer ran after all 10,000,000 every time; waited 407 ms in the fastest run, 466 ms median, 504 ms slowest | "10,000,000 microtasks run", "timer waited 407 ms", "median 466 ms" |

Not measurements: Egg's guess (A D B C) is what she says. The chips' timing follows the voice, and the order they enter and leave is the order the run printed. The counter and the waiting time climb to their measured values while she talks. The ruler's marks at 0.5 ms steps are a scale.
