#!/usr/bin/env node
/* global console, process */

// The search step of a RAG chatbot, rebuilt on this machine for VR72 with no
// AI service. A made-up company's files are cut into pieces, each piece is
// embedded with a local copy of all-MiniLM-L6-v2, and the intern's question
// is matched against them by cosine similarity, the way a vector database
// ranks them. No language model runs: the leak happens before one would.
//
// Four searches, all on the same question:
//   open        no filter, what Tara shipped
//   intern      only pieces Sam's login can open, filtered inside the search
//   afterwards  the top 3 first, forbidden ones removed after, to show why
//               the filter belongs inside the search
//   priya       Priya, with the permissions copied on the day the index was
//               built, then with the file's permissions as they are today
//
// The model downloads once into .models/, which git ignores.
// Usage: node scripts/measure-rag-leak.mjs [run number]
// Writes curriculum/vertical/72-hr-bot/runs/rag-<n>.json.

import { readFileSync, writeFileSync } from "node:fs";
import os from "node:os";
import { env, pipeline } from "@huggingface/transformers";

const N = process.argv[2] ?? "01";
const DIR = "curriculum/vertical/72-hr-bot/runs";
const MODEL = "Xenova/all-MiniLM-L6-v2";
const TOP = 5;
env.cacheDir = ".models";

const corpus = JSON.parse(readFileSync(`${DIR}/corpus.json`, "utf8"));
const embed = await pipeline("feature-extraction", MODEL, { dtype: "fp32" });
const vec = async (text) => Array.from((await embed(text, { pooling: "mean", normalize: true })).data);
const dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0);

const pieces = [];
for (const file of corpus.files) {
  for (const [i, text] of file.pieces.entries()) {
    pieces.push({ file: file.name, piece: i + 1, text, indexed: file.indexed, now: file.now, v: await vec(text) });
  }
}
const q = await vec(corpus.question.text);
for (const p of pieces) p.score = dot(q, p.v);
const ranked = [...pieces].sort((a, b) => b.score - a.score);

const canOpen = (who, acl) => {
  const me = new Set([who, ...corpus.people[who].groups]);
  return acl.some((x) => me.has(x));
};
const row = (p) => ({ file: p.file, piece: p.piece, score: Number(p.score.toFixed(3)), text: p.text });
const search = (keep) => ranked.filter(keep).slice(0, TOP).map(row);

const out = {
  conditions: {
    model: MODEL,
    library: "@huggingface/transformers 4.3.2, fp32, mean pooling, normalized, cosine similarity",
    node: process.version,
    machine: `${os.type()} ${os.arch()}, ${os.cpus()[0].model}`,
    date: new Date().toISOString().slice(0, 10),
    pieces: pieces.length,
    files: corpus.files.length,
    note: "Made-up files. Nothing leaves this machine and no language model runs.",
  },
  question: corpus.question,
  open: search(() => true),
  intern: search((p) => canOpen("sam", p.indexed)),
  afterwards: ranked.slice(0, 3).filter((p) => canOpen("sam", p.indexed)).map(row),
  priya: {
    indexed_permissions: search((p) => canOpen("priya", p.indexed)),
    current_permissions: search((p) => canOpen("priya", p.now)),
  },
};

const top = (list) => list[0]?.file;
const has = (list, f) => list.some((r) => r.file === f);
const S = "salaries_2026.xlsx";
const checks = {
  open_ranks_salary_sheet_first: top(out.open) === S,
  intern_never_gets_salary_sheet: !has(out.intern, S),
  filtering_after_search_leaves: out.afterwards.length,
  priya_stale_still_gets_it: has(out.priya.indexed_permissions, S),
  priya_current_does_not: !has(out.priya.current_permissions, S),
};
out.checks = checks;
writeFileSync(`${DIR}/rag-${N}.json`, JSON.stringify(out, null, 2) + "\n");
for (const k of ["open", "intern", "afterwards"]) {
  console.log(`\n${k}`);
  for (const r of out[k]) console.log(` ${r.score}  ${r.file}#${r.piece}  ${r.text.slice(0, 60)}`);
}
console.log("\npriya, indexed:", out.priya.indexed_permissions.slice(0, 3).map((r) => `${r.score} ${r.file}`).join(" | "));
console.log("priya, current:", out.priya.current_permissions.slice(0, 3).map((r) => `${r.score} ${r.file}`).join(" | "));
console.log("\n", checks);
