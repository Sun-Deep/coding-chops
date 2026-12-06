#!/usr/bin/env node
/* global console */
// VR81: lays the take out with a "your turn" stop after each of the
// interviewer's three questions (stems 1, 5 and 7), and gaps between lines
// cut to MAX_GAP. Writes:
//
//   audio/edit-map.json          the 10 lines on the edited timeline
//   audio/captions/edit.json     every word moved with its line
//   audio/master/edit.wav        the voice on the edited timeline, 48 kHz mono
//   audio/envelope.json          mouth openness a frame, per speaker
//   public/vr81/voice.mp3        the voice, for the reel
//   src/vertical/81-semantic-search/paced.json   the stops and the reel's end
//
// Usage: node scripts/vr81-pace.mjs
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const EP = "curriculum/vertical/81-semantic-search";
const A = `${EP}/audio`;
const FPS = 30;
const SR = 48000;
const MAX_GAP = 0.3;
const FREEZE = 2.9;
const FREEZE_AFTER = [1, 5, 7];
const LEAD = 0.4;
const TAIL = 1.6;

const rows = JSON.parse(readFileSync(`${A}/take-map.json`, "utf8"));
const words = JSON.parse(readFileSync(`${A}/captions/take.json`, "utf8"));

const shift = [0];
const freezes = [];
let offset = LEAD - rows[0].startS;
rows.forEach((r, i) => {
  shift[i + 1] = offset;
  const next = rows[i + 1];
  if (!next) return;
  const gap = next.startS - r.endS;
  let wanted = Math.min(gap, MAX_GAP);
  if (FREEZE_AFTER.includes(r.stem)) {
    freezes.push({ after: r.stem, at: +(r.endS + offset + 0.15).toFixed(3) });
    wanted = 0.15 + FREEZE;
  }
  offset += wanted - gap;
});
const edited = rows.map((r, i) => ({ ...r, startS: +(r.startS + shift[i + 1]).toFixed(3), endS: +(r.endS + shift[i + 1]).toFixed(3) }));
const end = +(edited[edited.length - 1].endS + TAIL).toFixed(3);
const stemOf = (w) => rows.findIndex((r, i) => w.startMs / 1000 < (rows[i + 1]?.startS ?? Infinity) - 0.05) + 1;
const moved = words.map((w) => {
  const d = Math.round(shift[stemOf(w)] * 1000);
  return { ...w, startMs: w.startMs + d, endMs: w.endMs + d };
});
writeFileSync(`${A}/edit-map.json`, "[\n" + edited.map((r) => "  " + JSON.stringify(r)).join(",\n") + "\n]\n");
writeFileSync(`${A}/captions/edit.json`, JSON.stringify(moved, null, 2) + "\n");
writeFileSync("src/vertical/81-semantic-search/paced.json", JSON.stringify({ end, freezes }, null, 1) + "\n");

const PAD = 0.08;
const parts = [];
const ins = [];
rows.forEach((r, i) => {
  const from = Math.max(0, r.startS - PAD);
  parts.push(`[0:a]atrim=${from.toFixed(3)}:${(r.endS + PAD).toFixed(3)},asetpts=PTS-STARTPTS,adelay=${Math.round((from + shift[i + 1]) * 1000)}:all=1[s${i}]`);
  ins.push(`[s${i}]`);
});
const graph = `${parts.join(";")};${ins.join("")}amix=inputs=${ins.length}:normalize=0,apad=whole_dur=${end}[out]`;
execFileSync("ffmpeg", ["-v", "error", "-y", "-i", `${A}/master/take.wav`, "-filter_complex", graph, "-map", "[out]", "-t", String(end), "-ar", String(SR), "-ac", "1", `${A}/master/edit.wav`]);
mkdirSync("public/vr81", { recursive: true });
execFileSync("ffmpeg", ["-v", "error", "-y", "-i", `${A}/master/edit.wav`, "-b:a", "192k", "public/vr81/voice.mp3"]);

const pcm = (path) => {
  const b = readFileSync(path);
  let o = 12;
  while (b.toString("ascii", o, o + 4) !== "data") o += 8 + b.readUInt32LE(o + 4);
  const n = b.readUInt32LE(o + 4) / 2;
  return Int16Array.from({ length: n }, (_, i) => b.readInt16LE(o + 8 + 2 * i));
};
const voice = pcm(`${A}/master/edit.wav`);
const frames = Math.ceil(end * FPS);
const rms = Array.from({ length: frames }, (_, f) => {
  const a = Math.floor((f / FPS) * SR);
  const b = Math.min(voice.length, Math.floor(((f + 1) / FPS) * SR));
  let s = 0;
  for (let i = a; i < b; i++) s += (voice[i] / 32768) ** 2;
  return b > a ? Math.sqrt(s / (b - a)) : 0;
});
const loud = [...rms].sort((x, y) => x - y)[Math.floor(frames * 0.97)];
const env = { egg: new Array(frames).fill(0), potato: new Array(frames).fill(0) };
for (let f = 0; f < frames; f++) {
  const t = f / FPS;
  const r = edited.find((x) => t >= x.startS - 0.05 && t < x.endS + 0.05);
  if (r) env[r.speaker][f] = +Math.min(1, Math.max(0, (rms[f] / loud - 0.08) * 1.15)).toFixed(3);
}
writeFileSync(`${A}/envelope.json`, JSON.stringify(env) + "\n");
console.log(`reel ${end} s (take ${rows[rows.length - 1].endS} s)`, "stops", freezes.map((f) => `${f.after}@${f.at}`).join(" "));
