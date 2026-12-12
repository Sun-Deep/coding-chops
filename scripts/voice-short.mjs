#!/usr/bin/env node
/* global console, process */
// Lays a short reel's voice take onto the reel: every line moves by the same
// lead-in, so the gaps the take was recorded with are kept. Writes, for the
// episode:
//
//   audio/edit-map.json, audio/captions/edit.json   the lines and words, moved
//   audio/envelope.json                             mouth openness a frame, per speaker
//   public/<dir>/voice.mp3                          the voice, from 0 with the lead-in
//
// Usage: node scripts/voice-short.mjs <episode folder name> <public dir> <lead-in seconds> <reel seconds>
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const [ep, pub, leadArg, endArg] = process.argv.slice(2);
if (!ep || !pub || !leadArg || !endArg)
  throw new Error("usage: voice-short.mjs <episode> <public dir> <lead> <end>");
const A = `curriculum/vertical/${ep}/audio`;
const LEAD = Number(leadArg);
const END = Number(endArg);
const FPS = 30;
const SR = 48000;
const rows = JSON.parse(readFileSync(`${A}/take-map.json`, "utf8"));
const words = JSON.parse(readFileSync(`${A}/captions/take.json`, "utf8"));
const edited = rows.map((r) => ({
  ...r,
  startS: +(r.startS + LEAD).toFixed(3),
  endS: +(r.endS + LEAD).toFixed(3),
}));
writeFileSync(
  `${A}/edit-map.json`,
  "[\n" + edited.map((r) => "  " + JSON.stringify(r)).join(",\n") + "\n]\n",
);
writeFileSync(
  `${A}/captions/edit.json`,
  JSON.stringify(
    words.map((w) => ({
      ...w,
      startMs: w.startMs + LEAD * 1000,
      endMs: w.endMs + LEAD * 1000,
    })),
    null,
    2,
  ) + "\n",
);
mkdirSync(`public/${pub}`, { recursive: true });
execFileSync("ffmpeg", [
  "-v",
  "error",
  "-y",
  "-i",
  `${A}/master/take.wav`,
  "-af",
  `adelay=${Math.round(LEAD * 1000)}:all=1,apad=whole_dur=${END}`,
  "-t",
  String(END),
  "-ar",
  String(SR),
  "-ac",
  "1",
  `${A}/master/edit.wav`,
]);
execFileSync("ffmpeg", [
  "-v",
  "error",
  "-y",
  "-i",
  `${A}/master/edit.wav`,
  "-b:a",
  "192k",
  `public/${pub}/voice.mp3`,
]);
const b = readFileSync(`${A}/master/edit.wav`);
let o = 12;
while (b.toString("ascii", o, o + 4) !== "data") o += 8 + b.readUInt32LE(o + 4);
const n = b.readUInt32LE(o + 4) / 2;
const pcm = Int16Array.from({ length: n }, (_, i) =>
  b.readInt16LE(o + 8 + 2 * i),
);
const frames = Math.ceil(END * FPS);
const rms = Array.from({ length: frames }, (_, f) => {
  const a = Math.floor((f / FPS) * SR);
  const e = Math.min(pcm.length, Math.floor(((f + 1) / FPS) * SR));
  let s = 0;
  for (let i = a; i < e; i++) s += (pcm[i] / 32768) ** 2;
  return e > a ? Math.sqrt(s / (e - a)) : 0;
});
const loud = [...rms].sort((x, y) => x - y)[Math.floor(frames * 0.97)];
// One mouth track per speaker in the take, whichever cast it is.
const env = Object.fromEntries(
  [...new Set(edited.map((x) => x.speaker))].map((who) => [
    who,
    new Array(frames).fill(0),
  ]),
);
for (let f = 0; f < frames; f++) {
  const t = f / FPS;
  const r = edited.find((x) => t >= x.startS - 0.05 && t < x.endS + 0.05);
  if (r)
    env[r.speaker][f] = +Math.min(
      1,
      Math.max(0, (rms[f] / loud - 0.08) * 1.15),
    ).toFixed(3);
}
writeFileSync(`${A}/envelope.json`, JSON.stringify(env) + "\n");
console.log(
  `${ep}: voice ${LEAD} s in, lines`,
  edited.map((r) => `${r.speaker} ${r.startS}-${r.endS}`).join(", "),
);
