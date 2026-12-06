# Vertical 79: Build an LRU cache, an interview role play

Status: rendered and checked on 5 Dec 2026; waiting on the creator's watch and understanding check. Nothing is committed.

The creator asked for one very important interview question, played as a real interview with real back and forth, more interactive than before, and allowed it to run long. Egg interviews this time and Potato is the candidate. He asks whether a get counts as a use before he codes, types a Map answer into the problem's stub, and the interviewer's test catches his bug: `get` never moved the key, so `put(3, 3)` threw out key 1 instead of key 2. He fixes it, then answers the senior follow-ups: what the cost is, what you build when the map does not keep order, why the list is doubly linked, and why each node stores its key.

The interactive part: three times the video stops after the interviewer's question, shows two or three answers and counts down from three before Potato answers, and the right answer lights. A needle top right is the interviewer's signal and moves with each thing he does well or badly; it grows into the verdict.

Voiced, 2D in Remotion, 2:59.7, one cut for Facebook, Instagram and YouTube Shorts.

## Files

`script.md` holds the lines and the facts. `code/lru-first.js` is the first answer, `code/lru.js` the fixed one; `code/lru-list.js` (the follow-up) and `code/lru-array.js` (for the cost) are measured but not typed. `runs/lru-01.json` is from `scripts/measure-lru-cache.mjs`; `measurements.md` traces every number on screen to it. `recording.md` says how the voice was made and laid out: `scripts/vr79-pace.mjs` puts in the cold open, the typing pauses, the two test runs and the three stops, from `src/vertical/79-lru-cache/typing.ts`. The reel is `src/vertical/79-lru-cache/`.
