import words from "../../../curriculum/vertical/71-poisoned-package/audio/captions/take.json";
import take from "../../../curriculum/vertical/71-poisoned-package/audio/take-map.json";
import { FPS } from "../../shared/video/timing";

type Token = { text: string; startMs: number; endMs: number };

/**
 * Captions, broken by hand for meaning and timed by whisper's word times,
 * after `scripts/retime-take-captions.mjs` moved the first words of each line
 * onto the line's measured start.
 *
 * Numbers stay in words, as they are said; the screen shows the figures.
 * ".env" is written as it is typed, though it is said "dot env".
 */
const PHRASES: string[] = [
  "Ravi, Microsoft's own\nPython package",
  "is stealing our\nsecrets right now.",
  "Then take your hands\noff the keyboard,",
  "because every time Python\nstarts, it sends them again.",
  "But I only installed it.",
  "I never even imported it.",
  "It hid a one-line file",
  "that Python runs on every\nstart, imported or not.",
  "So it ran on my tests,\nand on pip itself?",
  "Every one. And each time\nit took your tokens,",
  "your passwords, and\nyour .env file.",
  "And the CI run I started",
  "has our deploy keys\nand the cloud login!",
  "Then those are gone too.",
  "And uninstalling won't\nbring back what it sent.",
  "But it's Microsoft.\nHow did they let this through?",
  "Someone got its\npublishing access,",
  "and the poisoned version was\nonly up for thirty-one minutes.",
  "I installed it\neleven minutes in.",
  "So why is your\nlaptop clean?",
  "My lockfile pins the exact\nversion and its hash,",
  "so pip gave me\nthe checked one.",
  "So I change every secret",
  "and pin everything\nthe way you do?",
  "Yes, from a clean machine.",
  "And then update on purpose,",
  "because pinned means\nfixes wait for you too.",
];

const bare = (text: string) => text.toLowerCase().replace(/[^a-z0-9]/g, "");
const toFrame = (seconds: number) => Math.round(seconds * FPS);
const last = take[take.length - 1];

const build = () => {
  const tokens = words as Token[];
  const out: Array<{ from: number; to: number; text: string }> = [];
  let at = 0;
  for (const phrase of PHRASES) {
    const wanted = bare(phrase).length;
    const first = tokens[at];
    if (!first) throw new Error(`Caption ran out of words at "${phrase}"`);
    let have = 0;
    while (at < tokens.length && have < wanted) {
      have += bare(tokens[at].text).length;
      at += 1;
    }
    if (have !== wanted) {
      throw new Error(`Caption "${phrase}" does not match the transcript`);
    }
    out.push({ from: toFrame(first.startMs / 1000), to: 0, text: phrase });
  }
  if (at !== tokens.length) throw new Error("Captions left words unshown");
  out[0].from = 0;
  return out.map((line, i) => ({
    ...line,
    to: out[i + 1]?.from ?? toFrame(last.endS + 0.9),
  }));
};

export const LINES = build();
export const VOICE_END = toFrame(last.endS);
const DIGITS: Record<string, string[]> = {};
/** When a word is spoken, in seconds, the first time after `afterSeconds`. */
export const wordAt = (text: string, afterSeconds = 0) => {
  const want = [bare(text), ...(DIGITS[bare(text)] ?? [])];
  const hit = (words as Token[]).find(
    (w) =>
      w.startMs / 1000 >= afterSeconds - 0.05 &&
      (want.includes(bare(w.text)) || want.includes(bare(w.text.trim().split(/\s+/)[0]))),
  );
  if (!hit) throw new Error(`No word "${text}" after ${afterSeconds}s`);
  return hit.startMs / 1000;
};
export const STEMS = take;
