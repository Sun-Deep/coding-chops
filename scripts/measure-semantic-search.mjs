#!/usr/bin/env node
/* global console, process */

// VR81's numbers: the semantic search interview.
//
//   keyword   BM25 over the 24 help articles in data/articles.json (title and
//             body, lowercase words, common words dropped).
//   semantic  all-MiniLM-L6-v2 (the ONNX export cached from Qdrant on this
//             Mac), mean pooled and normalised; cosine similarity is the dot
//             product.
//   hybrid    reciprocal rank fusion of the two rankings, k = 60 (`hybrid`),
//             and a score fusion, BM25 scaled 0..1 plus the cosine (`fused`).
//   brute     one query against 1,000,000 random 384-number vectors, a dot
//             product with each: milliseconds, median of five.
//
// For each query: the top three of each method, with scores.
//
// Usage: node scripts/measure-semantic-search.mjs [run]
// Writes curriculum/vertical/81-semantic-search/runs/search-<n>.json.
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import os from "node:os";
import ort from "onnxruntime-node";

const N = process.argv[2] ?? "01";
const EP = "curriculum/vertical/81-semantic-search";
const HUB = `${os.homedir()}/.cache/huggingface/hub/models--Qdrant--all-MiniLM-L6-v2-onnx/snapshots`;
const SNAP = `${HUB}/${readdirSync(HUB)[0]}`;
const articles = JSON.parse(readFileSync(`${EP}/data/articles.json`, "utf8"));
// The query on screen is the first one; the others are every phrasing tried
// for the same problem, kept so the choice is on record.
const QUERIES = [
  "you took my money twice",
  "E1042",
  "money taken twice from my card",
  "I was charged twice for one order",
  "I paid two times for the same order",
  "double charge on my card",
  "my bank shows the payment twice",
];

// BERT's WordPiece, as tokenizer.json describes it: lowercase, split on
// spaces and punctuation, longest match first with "##" for the rest of a word.
const tok = JSON.parse(readFileSync(`${SNAP}/tokenizer.json`, "utf8"));
const vocab = tok.model.vocab;
const words = (text) =>
  text
    .toLowerCase()
    .normalize("NFC")
    .replace(/[\u0000-\u001f]/g, " ")
    .match(/[a-z0-9À-￿]+|[^\sa-z0-9]/g) ?? [];
const wordpiece = (w) => {
  const out = [];
  let start = 0;
  while (start < w.length) {
    let end = w.length;
    let piece = null;
    while (start < end) {
      const sub = (start > 0 ? "##" : "") + w.slice(start, end);
      if (sub in vocab) {
        piece = sub;
        break;
      }
      end--;
    }
    if (!piece) return ["[UNK]"];
    out.push(piece);
    start = end;
  }
  return out;
};
const encode = (text) => ["[CLS]", ...words(text).flatMap(wordpiece), "[SEP]"].slice(0, 128).map((p) => vocab[p]);

const session = await ort.InferenceSession.create(`${SNAP}/model.onnx`);
const embed = async (text) => {
  const ids = encode(text);
  const n = ids.length;
  const t = (a) => new ort.Tensor("int64", BigInt64Array.from(a.map(BigInt)), [1, n]);
  const out = await session.run({ input_ids: t(ids), attention_mask: t(ids.map(() => 1)), token_type_ids: t(ids.map(() => 0)) });
  const h = out.last_hidden_state.data;
  const d = h.length / n;
  const v = new Float32Array(d);
  for (let i = 0; i < n; i++) for (let j = 0; j < d; j++) v[j] += h[i * d + j] / n;
  const norm = Math.hypot(...v);
  return v.map((x) => x / norm);
};
const dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0);

// BM25.
const STOP = new Set("a an the i i'm my was is it to for of on in and or we you your our us be can at this that with from as if are".split(" "));
const terms = (text) => (text.toLowerCase().match(/[a-z0-9]+/g) ?? []).filter((w) => !STOP.has(w));
const docs = articles.map((a) => terms(`${a.title} ${a.body}`));
const avg = docs.reduce((s, d) => s + d.length, 0) / docs.length;
const df = new Map();
for (const d of docs) for (const w of new Set(d)) df.set(w, (df.get(w) ?? 0) + 1);
const bm25 = (q) =>
  docs.map((d) => {
    let s = 0;
    for (const w of new Set(terms(q))) {
      const f = d.filter((x) => x === w).length;
      if (!f) continue;
      const idf = Math.log(1 + (docs.length - df.get(w) + 0.5) / (df.get(w) + 0.5));
      s += (idf * f * 2.2) / (f + 1.2 * (0.25 + (0.75 * d.length) / avg));
    }
    return s;
  });

const vecs = [];
for (const a of articles) vecs.push(await embed(`${a.title}. ${a.body}`));
const rank = (scores) => scores.map((s, i) => ({ id: articles[i].id, title: articles[i].title, score: +s.toFixed(3) })).sort((x, y) => y.score - x.score);

const results = {};
for (const q of QUERIES) {
  const qv = await embed(q);
  const kw = rank(bm25(q));
  const se = rank(vecs.map((v) => dot(v, qv)));
  const rrf = new Map();
  [kw.filter((r) => r.score > 0), se].forEach((list) => list.forEach((r, i) => rrf.set(r.id, (rrf.get(r.id) ?? 0) + 1 / (60 + i + 1))));
  // Score fusion: BM25 scaled to 0..1 by the best match, plus the cosine.
  const kwMax = Math.max(...bm25(q), 1e-9);
  const sem = vecs.map((v) => dot(v, qv));
  const fused = rank(bm25(q).map((s, i) => 0.5 * (s / kwMax) + sem[i]));
  const hy = [...rrf.entries()].map(([id, s]) => ({ id, title: articles.find((a) => a.id === id).title, score: +s.toFixed(4) })).sort((x, y) => y.score - x.score);
  results[q] = {
    tokens: words(q).flatMap(wordpiece),
    keyword: { matched: kw.filter((r) => r.score > 0).length, top: kw.slice(0, 3) },
    semantic: { top: se.slice(0, 3), rank_of: Object.fromEntries(se.map((r, i) => [r.id, i + 1])) },
    hybrid: { top: hy.slice(0, 3) },
    fused: { top: fused.slice(0, 3) },
  };
}

// The vectors the reel draws, rounded: the first query and the article it should find.
const drawn = {
  query: Array.from(await embed(QUERIES[0]), (x) => +x.toFixed(4)),
  article: Array.from(vecs[articles.findIndex((a) => a.id === "dup-payment")], (x) => +x.toFixed(4)),
};
const tokens_e1024 = words("E1024").flatMap(wordpiece);

// Brute force: one query against a million vectors.
const D = 384;
const M = process.env.SKIP_BRUTE ? 1000 : 1_000_000;
const big = new Float32Array(M * D);
let seed = 81;
for (let i = 0; i < big.length; i++) big[i] = ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648) - 0.5;
const q = big.slice(0, D);
const times = [];
for (let r = 0; r < 5; r++) {
  const t0 = process.hrtime.bigint();
  let best = -Infinity;
  for (let i = 0; i < M; i++) {
    let s = 0;
    const o = i * D;
    for (let j = 0; j < D; j++) s += big[o + j] * q[j];
    if (s > best) best = s;
  }
  times.push(Number(process.hrtime.bigint() - t0) / 1e6);
}
times.sort((a, b) => a - b);

const out = {
  conditions: {
    node: process.version,
    machine: `${os.type()} ${os.arch()}, ${os.cpus()[0].model}`,
    date: new Date().toISOString().slice(0, 10),
    model: "sentence-transformers/all-MiniLM-L6-v2, ONNX export (Qdrant/all-MiniLM-L6-v2-onnx), 384 numbers, mean pooled, normalised",
    articles: articles.length,
    keyword: "BM25, k1 1.2, b 0.75, title and body, common words dropped",
    hybrid: "reciprocal rank fusion, k 60",
  },
  dims: D,
  results,
  tokens_e1024,
  drawn,
  brute: { vectors: M, dims: D, ms_median: +times[2].toFixed(1), ms_all: times.map((t) => +t.toFixed(1)) },
};
writeFileSync(`${EP}/runs/search-${N}.json`, JSON.stringify(out, null, 2) + "\n");
for (const qq of QUERIES) {
  const r = results[qq];
  console.log(`\n"${qq}" tokens ${r.tokens.join(" ")}`);
  console.log(" keyword", r.keyword.matched, r.keyword.top.map((x) => `${x.id} ${x.score}`).join(" | "));
  console.log(" semantic", r.semantic.top.map((x) => `${x.id} ${x.score}`).join(" | "));
  console.log(" rrf     ", r.hybrid.top.map((x) => `${x.id} ${x.score}`).join(" | "));
  console.log(" fused   ", r.fused.top.map((x) => `${x.id} ${x.score}`).join(" | "));
}
console.log("brute", out.brute);
