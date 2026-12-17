#!/usr/bin/env node
/* global console, process */
// Builds an episode's voice track from line clips in a chosen order, for a
// film whose edit does not follow the recording (VR93 cuts back to the
// present in the middle of a flashback, and adds pickup lines).
//
// Reads audio/edit-plan.json:
//   { "lead": 0.35, "tail": 5, "maxPause": 0.3,
//     "sources": { "main": "audio", "pickups": "pickups/audio" },
//     "segments": [ { "src": "main", "from": 0.05, "to": 6.54, "speaker": "narrator",
//                     "gap": 0.35, "label": "hook", "keepPauses": false }, ... ],
//     "corrections": [ ["Night", "Knight"], ... ] }
// Each source folder has master/take.wav and captions/take.json.
//
// A pause inside a clip longer than maxPause is shortened to maxPause, unless
// the segment keeps its pauses (the hesitation in "All eight... I think").
//
// Writes, for the episode: audio/master/edit.wav, audio/edit-map.json,
// audio/captions/edit.json, audio/envelope.json, and public/<dir>/voice.mp3.
//
// Usage: node scripts/assemble-voice-edit.mjs <episode folder name> <public dir>
import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const [ep, pub] = process.argv.slice(2);
if (!ep || !pub) throw new Error("usage: assemble-voice-edit.mjs <episode> <public dir>");
const EP = `curriculum/vertical/${ep}`;
const plan = JSON.parse(readFileSync(`${EP}/audio/edit-plan.json`, "utf8"));
const SR = 48000;
const FPS = 30;

const readWav = (file) => {
  const b = readFileSync(file);
  let o = 12;
  while (b.toString("ascii", o, o + 4) !== "data") o += 8 + b.readUInt32LE(o + 4);
  const n = b.readUInt32LE(o + 4) / 2;
  return Int16Array.from({ length: n }, (_, i) => b.readInt16LE(o + 8 + 2 * i));
};
// ffmpeg's silencedetect reports on stderr.
const silences = (file) => {
  const r = spawnSync("ffmpeg", ["-hide_banner", "-i", file, "-af", "silencedetect=noise=-40dB:d=0.12", "-f", "null", "-"], {
    encoding: "utf8",
  });
  const text = r.stderr;
  const starts = [...text.matchAll(/silence_start: ([\d.]+)/g)].map((m) => +m[1]);
  const ends = [...text.matchAll(/silence_end: ([\d.]+)/g)].map((m) => +m[1]);
  return starts.map((x, i) => [x, ends[i] ?? x]).filter(([x, y]) => y > x);
};

const src = {};
for (const [name, dir] of Object.entries(plan.sources)) {
  const wav = join(EP, dir, "master", "take.wav");
  src[name] = {
    pcm: readWav(wav),
    words: JSON.parse(readFileSync(join(EP, dir, "captions", "take.json"), "utf8")),
    quiet: silences(wav),
  };
}

// Each clip's words: whisper's timings drift at clip edges, so words are
// handed out by each clip's first word, in source order, as
// retime-take-captions.mjs does.
const bare = (x) => x.toLowerCase().replace(/[^a-z0-9']/g, "");
for (const name of Object.keys(src)) {
  const segs = plan.segments.filter((g) => g.src === name).sort((x, y) => x.from - y.from);
  const ws = src[name].words.filter((w) => w.text.trim() && w.text.trim() !== "-");
  const firsts = [];
  let k = 0;
  segs.forEach((g, i) => {
    const prevEnd = i ? segs[i - 1].to - 0.1 : -Infinity;
    // g.earliest overrides, for a word whisper put well before its clip.
    const earliest = g.earliest ?? Math.max(g.from - 1.2, prevEnd);
    while (k < ws.length && (bare(ws[k].text) !== bare(g.first) || ws[k].startMs / 1000 < earliest)) k++;
    if (k >= ws.length) throw new Error(`no first word "${g.first}" for ${g.label}`);
    firsts.push(k++);
  });
  segs.forEach((g, i) => {
    g.words = ws.slice(firsts[i], firsts[i + 1] ?? ws.length);
  });
}

const out = [];
const map = [];
const words = [];
let t = 0;
const pushSilence = (s) => {
  for (let i = 0; i < Math.round(s * SR); i++) out.push(0);
  t += s;
};
pushSilence(plan.lead ?? 0.3);
plan.segments.forEach((seg, k) => {
  if (k > 0) pushSilence(seg.gap ?? 0.3);
  const s = src[seg.src];
  // Pieces of the clip to keep, with long inner pauses cut down.
  const max = seg.keepPauses ? Infinity : (plan.maxPause ?? 0.3);
  const cuts = s.quiet
    .filter(([a, b]) => a > seg.from + 0.05 && b < seg.to - 0.05 && b - a > max)
    .map(([a, b]) => [a + max / 2, b - max / 2]);
  const pieces = [];
  let at = seg.from;
  for (const [a, b] of cuts) {
    pieces.push([at, a]);
    at = b;
  }
  pieces.push([at, seg.to]);
  const start = t;
  // Source time to edit time, piece by piece.
  const to = (x) => {
    let acc = start;
    for (const [a, b] of pieces) {
      if (x <= b) return acc + Math.max(0, x - a);
      acc += b - a;
    }
    return acc;
  };
  for (const [a, b] of pieces) {
    const i0 = Math.round(a * SR);
    const i1 = Math.round(b * SR);
    for (let i = i0; i < i1; i++) out.push(s.pcm[i] ?? 0);
    t += (i1 - i0) / SR;
  }
  // Short fades at the clip's ends, so no cut clicks.
  const f = Math.round(0.012 * SR);
  const n0 = Math.round(start * SR);
  const n1 = out.length;
  for (let i = 0; i < f; i++) {
    out[n0 + i] = Math.round(out[n0 + i] * (i / f));
    out[n1 - 1 - i] = Math.round(out[n1 - 1 - i] * (i / f));
  }
  map.push({ stem: k + 1, speaker: seg.speaker, label: seg.label ?? "", src: seg.src, startS: +start.toFixed(3), endS: +t.toFixed(3) });
  for (const w of seg.words) {
    const ws = w.startMs / 1000;
    const a = Math.max(start, to(Math.max(ws, seg.from)));
    const b = Math.min(t, Math.max(a + 0.05, to(Math.min(w.endMs / 1000, seg.to))));
    words.push({ ...w, startMs: Math.round(a * 1000), endMs: Math.round(b * 1000), timestampMs: Math.round(((a + b) / 2) * 1000) });
  }
});
pushSilence(plan.tail ?? 4);
// Whisper starts a clip's first word too early when it follows a silence;
// keep words in order and never before their own clip.
for (let i = 1; i < words.length; i++) if (words[i].startMs < words[i - 1].startMs) words[i].startMs = words[i - 1].startMs;
// A correction is [from, to] or [from, to, next word], the third pinning it
// to one place (VR93's "Knight systems" is "Knight's systems").
for (const [from, to, next] of plan.corrections ?? [])
  words.forEach((w, i) => {
    if (w.text.trim() !== from) return;
    if (next && bare(words[i + 1]?.text ?? "") !== bare(next)) return;
    w.text = w.text.replace(from, to);
  });

const END = t;
mkdirSync(`${EP}/audio/master`, { recursive: true });
mkdirSync(`${EP}/audio/captions`, { recursive: true });
const buf = Buffer.alloc(44 + out.length * 2);
buf.write("RIFF", 0);
buf.writeUInt32LE(36 + out.length * 2, 4);
buf.write("WAVEfmt ", 8);
buf.writeUInt32LE(16, 16);
buf.writeUInt16LE(1, 20);
buf.writeUInt16LE(1, 22);
buf.writeUInt32LE(SR, 24);
buf.writeUInt32LE(SR * 2, 28);
buf.writeUInt16LE(2, 32);
buf.writeUInt16LE(16, 34);
buf.write("data", 36);
buf.writeUInt32LE(out.length * 2, 40);
out.forEach((v, i) => buf.writeInt16LE(Math.max(-32768, Math.min(32767, v)), 44 + 2 * i));
writeFileSync(`${EP}/audio/master/edit.wav`, buf);
writeFileSync(`${EP}/audio/edit-map.json`, "[\n" + map.map((r) => "  " + JSON.stringify(r)).join(",\n") + "\n]\n");
writeFileSync(`${EP}/audio/captions/edit.json`, JSON.stringify(words, null, 2) + "\n");
mkdirSync(`public/${pub}`, { recursive: true });
execFileSync("ffmpeg", ["-v", "error", "-y", "-i", `${EP}/audio/master/edit.wav`, "-b:a", "192k", `public/${pub}/voice.mp3`]);

const frames = Math.ceil(END * FPS);
const rms = Array.from({ length: frames }, (_, f) => {
  const a = Math.floor((f / FPS) * SR);
  const e = Math.min(out.length, Math.floor(((f + 1) / FPS) * SR));
  let s = 0;
  for (let i = a; i < e; i++) s += (out[i] / 32768) ** 2;
  return e > a ? Math.sqrt(s / (e - a)) : 0;
});
const loud = [...rms].sort((x, y) => x - y)[Math.floor(frames * 0.97)];
const env = Object.fromEntries([...new Set(map.map((x) => x.speaker))].map((who) => [who, new Array(frames).fill(0)]));
for (let f = 0; f < frames; f++) {
  const tt = f / FPS;
  const r = map.find((x) => tt >= x.startS - 0.05 && tt < x.endS + 0.05);
  if (r) env[r.speaker][f] = +Math.min(1, Math.max(0, (rms[f] / loud - 0.08) * 1.15)).toFixed(3);
}
writeFileSync(`${EP}/audio/envelope.json`, JSON.stringify(env) + "\n");
console.log(`${ep}: ${map.length} clips, ${END.toFixed(2)} s`);
for (const r of map) console.log(`  ${String(r.stem).padStart(2)} ${r.speaker.padEnd(8)} ${r.startS.toFixed(2)}-${r.endS.toFixed(2)} ${r.label}`);
