# Vertical 80: What does this print? An event loop interview

Status: rendered and checked on 6 Dec 2026; waiting on the creator's watch and understanding check. Nothing is committed.

The creator asked for another mock interview, more interactive, and capped length at 2:30 after VR79 ran three minutes. Potato interviews a front-end round with no laptop and shows three snippets; Egg says what each prints. Before every answer the video stops and the viewer picks one of three outputs during a three-second count. Egg gets the first one wrong (A D B C; Node prints A D C B), works out the two queues, gets the `async`/`await` one right, and then explains microtask starvation: ten million chained microtasks held a 0 ms timer for at least 407 ms.

The picture is one machine the whole way: the snippet, the microtask queue, the task queue and the console. Each callback is a chip that drops into its queue when its line runs and leaves for the console when the loop takes it. It ends on the loop as a list: run the code on the stack, run every microtask, take one task, back to 2.

Voiced, 2D in Remotion, 1:46.7.

## Files

`script.md` holds the lines and the facts. `code/q1.js`, `q2.js` and `q3.js` are the snippets on screen. `runs/loop-01.json` is from `scripts/measure-event-loop.mjs`; `measurements.md` traces every output and time on screen to it. `recording.md` says how the voice was made and laid out by `scripts/vr80-pace.mjs`. The reel is `src/vertical/80-event-loop/`.
