#!/usr/bin/env node
/* global console */
// VR79: lays the take out with the cold open, the typing, the two test runs and
// the three "your turn" stops, from `pace` in src/vertical/79-lru-cache/typing.ts.
// Writes:
//
//   audio/edit-map.json          the cold open and the 22 lines on the edited timeline
//   audio/captions/edit.json     every word moved with its line, the cold open's first
//   audio/master/edit.wav        the voice on the edited timeline, 48 kHz mono
//   audio/envelope.json          mouth openness a frame, per speaker, from edit.wav
//   public/vr79/voice.mp3        the voice, for the reel
//   public/vr79/keys.wav         every key Potato types, one track
//   src/vertical/79-lru-cache/paced.json   typed edits, runs and stops, for the reel
//
// Usage: node --experimental-strip-types --no-warnings scripts/vr79-pace.mjs
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { opKeys, pace } from "../src/vertical/79-lru-cache/typing.ts";

const EP = "curriculum/vertical/79-lru-cache";
const A = `${EP}/audio`;
const FPS = 30;
const SR = 48000;
const rows = JSON.parse(readFileSync(`${A}/take-map.json`, "utf8"));
const words = JSON.parse(readFileSync(`${A}/captions/take.json`, "utf8"));
const out = pace(rows, words);

const stemOf = (w) => rows.findIndex((r, i) => w.startMs / 1000 < (rows[i + 1]?.startS ?? Infinity) - 0.05) + 1;
const cold = rows[9];
const coldWords = words
  .filter((w) => w.startMs / 1000 >= cold.startS - 0.05 && w.startMs / 1000 < cold.endS)
  .map((w) => ({ ...w, startMs: Math.round(w.startMs + out.coldShift * 1000), endMs: Math.round(w.endMs + out.coldShift * 1000) }));
const moved = words.map((w) => {
  const d = Math.round(out.shift[stemOf(w)] * 1000);
  return { ...w, startMs: w.startMs + d, endMs: w.endMs + d };
});
writeFileSync(`${A}/edit-map.json`, "[\n" + out.edited.map((r) => "  " + JSON.stringify(r)).join(",\n") + "\n]\n");
mkdirSync(`${A}/captions`, { recursive: true });
writeFileSync(`${A}/captions/edit.json`, JSON.stringify([...coldWords, ...moved], null, 2) + "\n");
writeFileSync(
  "src/vertical/79-lru-cache/paced.json",
  JSON.stringify({ end: out.end, start1: out.start1, freezes: out.freezes, runs: out.runs, typed: out.timed }, null, 1) + "\n",
);

// The voice: each line from just before it starts to just after it ends, at its new place.
const PAD = 0.08;
const parts = [];
const ins = [];
const place = (from, to, at, i) => {
  parts.push(`[0:a]atrim=${from.toFixed(3)}:${to.toFixed(3)},asetpts=PTS-STARTPTS,adelay=${Math.round(at * 1000)}:all=1[s${i}]`);
  ins.push(`[s${i}]`);
};
place(Math.max(0, cold.startS - PAD), cold.endS + PAD, Math.max(0, cold.startS - PAD + out.coldShift), 99);
rows.forEach((r, i) => {
  const from = Math.max(0, r.startS - PAD);
  place(from, r.endS + PAD, from + out.shift[i + 1], i);
});
const graph = `${parts.join(";")};${ins.join("")}amix=inputs=${ins.length}:normalize=0,apad=whole_dur=${out.end}[out]`;
execFileSync("ffmpeg", ["-v", "error", "-y", "-i", `${A}/master/take.wav`, "-filter_complex", graph, "-map", "[out]", "-t", String(out.end), "-ar", String(SR), "-ac", "1", `${A}/master/edit.wav`]);
mkdirSync("public/vr79", { recursive: true });
execFileSync("ffmpeg", ["-v", "error", "-y", "-i", `${A}/master/edit.wav`, "-b:a", "192k", "public/vr79/voice.mp3"]);

// Mouth openness: RMS a frame, scaled so a loud syllable is 1, given to whoever's line it is.
const pcm = (path) => {
  const b = readFileSync(path);
  let o = 12;
  while (b.toString("ascii", o, o + 4) !== "data") o += 8 + b.readUInt32LE(o + 4);
  const n = b.readUInt32LE(o + 4) / 2;
  return Int16Array.from({ length: n }, (_, i) => b.readInt16LE(o + 8 + 2 * i));
};
const voice = pcm(`${A}/master/edit.wav`);
const frames = Math.ceil(out.end * FPS);
const rms = Array.from({ length: frames }, (_, f) => {
  const a = Math.floor((f / FPS) * SR);
  const b = Math.min(voice.length, Math.floor(((f + 1) / FPS) * SR));
  let s = 0;
  for (let i = a; i < b; i++) s += (voice[i] / 32768) ** 2;
  return b > a ? Math.sqrt(s / (b - a)) : 0;
});
const sorted = [...rms].sort((x, y) => x - y);
const loud = sorted[Math.floor(sorted.length * 0.97)];
const env = { egg: new Array(frames).fill(0), potato: new Array(frames).fill(0) };
for (let f = 0; f < frames; f++) {
  const t = f / FPS;
  const r = out.edited.find((x) => t >= x.startS - 0.05 && t < x.endS + 0.05);
  if (!r) continue;
  env[r.speaker][f] = +Math.min(1, Math.max(0, (rms[f] / loud - 0.08) * 1.15)).toFixed(3);
}
writeFileSync(`${A}/envelope.json`, JSON.stringify(env) + "\n");

// Keys: one Kenney click each, louder where nobody is talking over them.
const clicks = [2, 3, 4, 5].map((k) => pcm(`public/sfx/kenney/click_00${k}.wav`));
const keys = out.timed.flatMap(opKeys).sort((a, b) => a - b);
const talking = (t) => out.edited.some((r) => t > r.startS - 0.05 && t < r.endS + 0.05);
const mix = new Float32Array(Math.ceil(out.end * SR) + SR);
keys.forEach((t, i) => {
  const c = clicks[(i * 3) % 4];
  const gain = (talking(t) ? 1 : 2.4) * 0.16 * (0.8 + 0.4 * (((Math.sin(i * 12.9898) * 43758.5453) % 1) + 1) / 2);
  const at = Math.round(t * SR);
  for (let j = 0; j < c.length && at + j < mix.length; j++) mix[at + j] += (c[j] / 32768) * gain;
});
const data = Buffer.alloc(mix.length * 2);
mix.forEach((v, i) => data.writeInt16LE(Math.max(-32768, Math.min(32767, Math.round(v * 32767))), i * 2));
const head = Buffer.alloc(44);
head.write("RIFF", 0);
head.writeUInt32LE(36 + data.length, 4);
head.write("WAVEfmt ", 8);
head.writeUInt32LE(16, 16);
head.writeUInt16LE(1, 20);
head.writeUInt16LE(1, 22);
head.writeUInt32LE(SR, 24);
head.writeUInt32LE(SR * 2, 28);
head.writeUInt16LE(2, 32);
head.writeUInt16LE(16, 34);
head.write("data", 36);
head.writeUInt32LE(data.length, 40);
writeFileSync("public/vr79/keys.wav", Buffer.concat([head, data]));

console.log(`reel ${out.end.toFixed(2)} s (take ${rows[rows.length - 1].endS.toFixed(2)} s), stem 1 at ${out.start1}, ${keys.length} keys`);
console.log("freezes", out.freezes.map((f) => `${f.after}@${f.at.toFixed(2)}`).join(" "), "runs", out.runs.map((r) => `${r.after}@${r.at.toFixed(2)}`).join(" "));
for (let s = 1; s < rows.length; s++) {
  const add = out.shift[s + 1] - out.shift[s];
  if (Math.abs(add) > 0.05) console.log(`  after stem ${s}: ${add > 0 ? "+" : ""}${add.toFixed(2)} s`);
}
