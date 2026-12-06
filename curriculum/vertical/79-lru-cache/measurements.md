# Measurements

From `runs/lru-01.json`: `scripts/measure-lru-cache.mjs`, 5 Dec 2026, Node 22.14.0, Apple M5 Pro.

| What | Result | On screen |
| --- | --- | --- |
| `code/lru-first.js`, capacity 2: `put(1, 1) put(2, 2) get(1) put(3, 3) get(1) get(2)` | `get(1)` 1; `put(3, 3)` evicts 1; `get(1)` -1; `get(2)` 2. Key order after each call: [1], [1, 2], [1, 2], [2, 3], [2, 3], [2, 3] | the cold open, the first run, the replay in stem 11 |
| `code/lru.js`, the same calls | `get(1)` 1; `put(3, 3)` evicts 2; `get(1)` 1; `get(2)` -1. Order: [1], [1, 2], [2, 1], [1, 3], [3, 1], [3, 1] | the second run |
| `code/lru-list.js`, the same calls | same results as `lru.js` | not on screen; the list in the follow-up is a drawing |
| ns per get, full cache, random keys, median of 5 rounds: Map (`lru.js`) | 56, 52, 64, 221 at 1K, 10K, 100K, 1M keys | the cost chart, "221 ns" |
| the same for an array that keeps the order (`code/lru-array.js`) | 177, 1,328, 12,989, 128,876 | the cost chart, "128,876 ns" |
| linked list (`lru-list.js`) | 9, 10, 19, 41 | not on screen |

Not measurements: the shelves in the rule scene (keys 1 to 4, capacity 3), the Map scene (7, 4, 9), the problem card (5, 8, 2 in four slots) and the follow-up's list (3, 1, 2) are drawings that show the rule. The needle is the interviewer's impression and carries no number. "Next round" and the three ticks are the verdict Egg says.
