# Sources

- HTML Living Standard, event loop processing model: one task per turn, then a microtask checkpoint that runs every queued microtask, including ones queued during the checkpoint, then rendering. This is why C beats B, and why microtasks that keep queueing more block both timers and paint.
- ECMAScript: `await` on a value suspends the async function and resumes it in a promise job, which is a microtask; the code before the first `await` runs synchronously when the function is called.
- Node.js timers documentation: a delay below 1 is set to 1, so `setTimeout(fn, 0)` is `setTimeout(fn, 1)`.
