#!/usr/bin/env node
/* global console, process */

// whisper.cpp times the first words of each of its segments badly on a
// dialogue take: it put "So I just" 0.8 s before the line began, inside the
// silence between speakers. The take map's line starts are measured from the
// audio with silencedetect, so they win. Words that start before their line
// does are spread over the gap up to the first word whisper timed inside the
// line (the first one at least 0.25 s in), by length, and no word runs past
// its line's end.
//
// Usage: node scripts/retime-take-captions.mjs <episode-audio-dir>
// Run after transcribe-narration.mjs, including after --recorrect.

import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";

const dir = process.argv[2];
if (!dir) throw new Error("usage: node scripts/retime-take-captions.mjs <audio-dir>");
const map = JSON.parse(readFileSync(path.join(dir, "take-map.json"), "utf8"));
const file = path.join(dir, "captions", "take.json");
const words = JSON.parse(readFileSync(file, "utf8"));
const bare = (s) => s.trim().toLowerCase().replace(/[^a-z0-9']/g, "");

// Each line's words, found by its first word, in order. A word more than
// 1.2 s before the line starts belongs to the line before: VR68's "ten
// megabyte list" would otherwise take the start of Tara's "Ten megabytes".
// A word that starts before the previous line ends is that line's last word,
// even when it is the same word: VR92's line 4 ends on "UNION" and line 5
// starts with it.
const firsts = [];
let k = 0;
map.forEach((line, i) => {
  const prevEnd = i ? map[i - 1].endS * 1000 - 100 : -Infinity;
  const earliest = Math.max(line.startS * 1000 - 1200, prevEnd);
  while (bare(words[k].text) !== bare(line.firstWord) || words[k].startMs < earliest) k++;
  firsts.push(k++);
});
let moved = 0;
map.forEach((line, i) => {
  const own = words.slice(firsts[i], firsts[i + 1] ?? words.length);
  const start = line.startS * 1000;
  const end = line.endS * 1000;
  const early = own.findIndex((w) => w.startMs >= start + 250);
  const lead = own.slice(0, early === -1 ? own.length : early);
  if (lead.length > 1 || (lead.length && lead[0].startMs < start - 40)) {
    const until = early === -1 ? end : own[early].startMs;
    const total = lead.reduce((n, w) => n + bare(w.text).length + 1, 0);
    let t = start;
    for (const w of lead) {
      const span = ((until - start) * (bare(w.text).length + 1)) / total;
      w.startMs = Math.round(t);
      w.endMs = Math.round(t + span);
      t += span;
      moved++;
    }
  }
  for (const w of own) {
    w.endMs = Math.min(w.endMs, end);
    w.startMs = Math.max(w.startMs, start);
    w.timestampMs = Math.round((w.startMs + w.endMs) / 2);
  }
});
writeFileSync(file, `${JSON.stringify(words, null, 2)}\n`);
console.log(`retimed ${moved} words in ${map.length} lines`);
