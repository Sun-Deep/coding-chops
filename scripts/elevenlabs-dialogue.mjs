#!/usr/bin/env node
/* global console, process, fetch */

// Generates an episode's dialogue take through the ElevenLabs API, instead of
// the browser. Reads the "Copy for ElevenLabs" block from the episode's
// script.md and one audio tag per line from audio/tags.json, and writes the
// take to audio/ElevenLabs_<date>_take-<n>_<model>.mp3.
//
// The key is read from ELEVENLABS_API_KEY in the repository's .env, which git
// ignores. Never commit it.
//
// One take per episode: credits are the creator's money, and a take a few
// seconds over a minute is fine. Ask before generating a second.
//
// Usage: node scripts/elevenlabs-dialogue.mjs <episode-dir> [take number]
// Voices: Tara is Jessica (Playful, Bright, Warm), Ravi is Chris Anthony, the
// same as VR64 to VR70. Both are library voices, which the API only allows on
// a paid plan.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const VOICES = {
  tara: "r1KmysJdVYZjJCm4mL3b",
  ravi: "uKGPYP2uuyRQv8SeFre0",
  // VR75's cast: Egg is Laura (Enthusiast, Quirky Attitude), Potato is Roger
  // (Laid-Back, Casual, Resonant), both premade voices.
  egg: "FGY2WhTYpPnrIDTdsKH5",
  potato: "CwhRBWXzGAHq8TQ4Fs17",
  // The cat and dog cast, from 11 Dec 2026. Moose, the big unimpressed Maine
  // Coon, is Callum (Husky Trickster): gravelly, slow, a little sly. Bean, the
  // small eager French Bulldog, is Liam (Energetic): young, quick, bright.
  moose: "N2lVS1w4EtoT3dr4eOWO",
  bean: "TX3LPaxmHKxFdv7VOQHJ",
  // Pip and Mochi, from 14 Dec 2026, keep the same two voices: Pip, the eager
  // bear cub, is Liam; Mochi, the dry bunny, is Callum.
  pip: "TX3LPaxmHKxFdv7VOQHJ",
  mochi: "N2lVS1w4EtoT3dr4eOWO",
  // The narrator for films told as docu-drama, from VR93: Brian (Deep,
  // Resonant and Comforting), a premade American voice.
  narrator: "nPczCjzI2devNBz1zQrb",
};
const MODEL = process.env.ELEVENLABS_DIALOGUE_MODEL ?? "eleven_v4";
const FORMAT = process.env.ELEVENLABS_FORMAT ?? "mp3_44100_128";

const loadEnv = () => {
  if (!existsSync(".env")) return;
  for (const line of readFileSync(".env", "utf8").split("\n")) {
    const m = line.match(/^([A-Z0-9_]+)=(.*)$/);
    if (m && !process.env[m[1]]) process.env[m[1]] = m[2].trim();
  }
};

const [dir, take = "1"] = process.argv.slice(2);
if (!dir) throw new Error("usage: node scripts/elevenlabs-dialogue.mjs <episode-dir> [take]");
loadEnv();
const key = process.env.ELEVENLABS_API_KEY;
if (!key) throw new Error("ELEVENLABS_API_KEY is not set in .env");

const script = readFileSync(join(dir, "script.md"), "utf8");
const block = script.split("```text\n")[1].split("```")[0];
const lines = block
  .split("\n")
  .filter((l) => l.trim())
  .map((l) => {
    const [who, ...rest] = l.split(": ");
    return { who: who.toLowerCase(), text: rest.join(": ") };
  });
const tags = JSON.parse(readFileSync(join(dir, "audio", "tags.json"), "utf8"));
if (tags.length !== lines.length) throw new Error(`${tags.length} tags for ${lines.length} lines`);

const inputs = lines.map((l, i) => {
  if (!VOICES[l.who]) throw new Error(`no voice for ${l.who}`);
  return { text: `${tags[i]} ${l.text}`.trim(), voice_id: VOICES[l.who] };
});

const res = await fetch(`https://api.elevenlabs.io/v1/text-to-dialogue?output_format=${FORMAT}`, {
  method: "POST",
  headers: { "xi-api-key": key, "Content-Type": "application/json" },
  body: JSON.stringify({ model_id: MODEL, inputs, settings: { stability: 0 } }),
});
if (!res.ok) throw new Error(`ElevenLabs ${res.status}: ${(await res.text()).slice(0, 300)}`);
const stamp = new Date().toISOString().slice(0, 19).replace(/:/g, "_");
const out = join(dir, "audio", `ElevenLabs_${stamp}_take-${take}_${MODEL}.mp3`);
writeFileSync(out, Buffer.from(await res.arrayBuffer()));
console.log(`wrote ${out} (${lines.length} lines, ${MODEL}, ${FORMAT})`);
