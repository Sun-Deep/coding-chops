setTimeout(() => console.log("timer"), 0);
let n = 0;
function again() {
  if (++n < 1e7) queueMicrotask(again);
}
queueMicrotask(again);
