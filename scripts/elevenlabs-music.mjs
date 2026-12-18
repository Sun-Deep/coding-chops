#!/usr/bin/env node
/* global console, process, fetch, Buffer */

// Makes one instrumental score from a composition plan with ElevenLabs Music.
// Every call costs credits, so it stops if the output file is already there.
//
// Usage: node scripts/elevenlabs-music.mjs <plan.json> <out.mp3>

import { existsSync, readFileSync, writeFileSync } from "node:fs";

const [planPath, out] = process.argv.slice(2);
if (!planPath || !out) {
  console.error(
    "usage: node scripts/elevenlabs-music.mjs <plan.json> <out.mp3>",
  );
  process.exit(1);
}
if (existsSync(out)) {
  console.error(`${out} exists: a second take costs credits, so ask first`);
  process.exit(1);
}
for (const line of readFileSync(".env", "utf8").split("\n")) {
  const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
  if (m && !process.env[m[1]]) process.env[m[1]] = m[2].trim();
}
const res = await fetch(
  "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192",
  {
    method: "POST",
    headers: {
      "xi-api-key": process.env.ELEVENLABS_API_KEY,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      composition_plan: JSON.parse(readFileSync(planPath, "utf8")),
      model_id: "music_v1",
    }),
  },
);
if (!res.ok) {
  console.error("music failed", res.status, (await res.text()).slice(0, 400));
  process.exit(1);
}
writeFileSync(out, Buffer.from(await res.arrayBuffer()));
console.log("wrote", out);
