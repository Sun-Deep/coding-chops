# Script

Status: written and finalized 6 Dec 2026 without a review round, as the creator asked. A mock interview with real back and forth: Potato interviews, Egg answers. Voiced, 2D. The creator capped length at 2:30 after VR79 ran 3:00, so this one is built around three short code snippets the interviewer shows, with no typing.

Working title: What does this print? I said B before C.

## Why this question

"What does this code print?" with a `setTimeout`, a promise and an `async` function is asked in almost every JavaScript and frontend interview at mid and senior level, and most candidates get the first one wrong the same way: they expect a zero-millisecond timer to run before a promise. The question is a prediction, so the viewer can play along and check themselves against the real output. The senior follow-up is microtask starvation: a timer that never gets its turn.

## Shape

Each round is a prediction. The interviewer shows a snippet, the video stops with three possible outputs and a three-second count, then Egg answers and the real output prints.

- **Round 1, `setTimeout` against `Promise.then`.** Egg says A D B C. Node prints A D C B. She works out why: two queues, and the loop empties the microtask queue first.
- **What 0 ms means.** Our run: a 0 ms timer fired after a median 1.3 ms.
- **Round 2, `async`/`await`.** She gets 1 4 2 3 right and says why.
- **Round 3, a microtask that queues another.** Ten million of them held a 0 ms timer for at least 407 ms (median 466 ms, eleven runs).
- **The verdict.** He grades the explanation, not the memorised order.

Compared with VR78 and VR79: no clarifying question, no typing, no failing test and fix, no cold open. The shape is three predictions with the wrong one first.

## Copy for ElevenLabs

```text
Potato: Frontend round, no laptop. Read these four lines and tell me exactly what they print, in order.
Egg: A and D first, because they're plain code. Then B, since its timer is zero and it was scheduled before the promise, and C last.
Potato: Here's what Node actually prints. A, D, C, B. So why did C beat a zero millisecond timer?
Egg: Oh, because they wait in different queues. The timer's callback goes in the task queue, but a promise's then goes in the microtask queue.
Egg: And when the call stack is empty, the event loop runs every microtask first and only then takes the next task, so C jumps ahead of B.
Potato: So what does zero milliseconds actually promise you?
Egg: Only that it won't run sooner. In our run a zero timer took about a millisecond, and it still waits for the stack and every microtask.
Potato: Next one, with an async function this time. What prints?
Egg: One first, because calling an async function runs it straight away until the first await. The await puts the rest in the microtask queue, so four prints, then two, and the timer's three comes last.
Potato: One, four, two, three. Right. Last one, and this is the one that sinks people. A microtask keeps queueing another microtask. When does the timer run?
Egg: Not until the microtask queue is empty, because the loop always drains it before a task. Ten million of them held a zero millisecond timer for four hundred milliseconds, and in a browser the page can't even repaint.
Potato: Good. Plenty of people memorise the order, but you explained the queues, and that's what I'm actually grading.
```

Each line is one stem, `stem-01` to `stem-12`.

## Facts that must stay exact

- `code/q1.js` prints A, D, C, B; `code/q2.js` prints 1, 4, 2, 3; both the same in ten runs (`runs/loop-01.json`).
- 1,000 `setTimeout(fn, 0)` calls one after another on an idle Node process: median 1.3 ms, worst 1.5 ms. Node treats a delay under 1 ms as 1 ms.
- `code/q3.js`'s shape with 10,000,000 (`1e7`) chained microtasks: the 0 ms timer ran only after all ten million, in every one of eleven runs; it waited 407 ms in the fastest run and 466 ms at the median. Egg's "four hundred milliseconds" is the fastest run, rounded down.
- The HTML event loop runs a microtask checkpoint after each task and before rendering, so microtasks that keep queueing more block both timers and paint.

The interview and the two speakers are the story. Every number on screen comes from the run.
