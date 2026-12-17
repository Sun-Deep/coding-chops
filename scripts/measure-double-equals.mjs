// VR91: what == and === say about a missing price, run in Node.
// Writes curriculum/vertical/91-double-equals/runs/node-01.json.
import { writeFileSync } from "node:fs";

const cases = ["", " ", "0", "0.00", null, undefined, "abc"];
const show = (v) =>
  v === undefined ? "undefined" : Number.isNaN(v) ? "NaN" : JSON.stringify(v);
const rows = cases.map((v) => ({
  price: show(v),
  looseEqualsZero: v == 0,
  strictEqualsZero: v === 0,
  numberOf: show(Number(v)),
}));

// The checkout line from the story, both ways, on an order whose price came
// through as empty text because the price service was down.
const charged = (price, strict) => {
  const free = strict ? price === 0 : price == 0;
  return free ? "skipped payment" : "sent to payment";
};
const order = { item: "mechanical keyboard", price: "" };

const run = {
  node: process.version,
  measuredOn: new Date().toISOString().slice(0, 10),
  rows,
  checkout: {
    order,
    withDoubleEquals: charged(order.price, false),
    withTripleEquals: charged(order.price, true),
  },
};
writeFileSync(
  new URL("../curriculum/vertical/91-double-equals/runs/node-01.json", import.meta.url),
  JSON.stringify(run, null, 2) + "\n",
);
console.log(JSON.stringify(run, null, 2));
