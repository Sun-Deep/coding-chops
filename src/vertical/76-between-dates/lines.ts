import words from "../../../curriculum/vertical/76-between-dates/audio/captions/take.json";
import take from "../../../curriculum/vertical/76-between-dates/audio/take-map.json";
import { FPS } from "../../shared/video/timing";

type Token = { text: string; startMs: number; endMs: number };

/**
 * Captions, broken by hand for meaning and timed by whisper's word times,
 * after `scripts/retime-take-captions.mjs` moved the first words of each line
 * onto the line's measured start. The last two are the payoff, set large.
 */
const PHRASES: string[] = [
  "Potato, our November report says\nCyber Monday made zero dollars!",
  "Zero? Cyber Monday was our\nbiggest day of the whole year!",
  "I wrote created_at between\nNovember 1st and November 30th,",
  "so the 30th is in there.",
  "Only its first instant.",
  "November 30th means midnight,",
  "so every order after\n12 a.m. is left out.",
  "That's 4,100 orders,",
  "and the boss already sent this\nreport to the investors!",
  "Then fix it before they read it!",
  "Easy! I'll end it at\n11:59 and 59 seconds.",
  "That still loses the last second!",
  "Our timestamps keep microseconds,\nand 12 orders landed in it.",
  "Then how do I ask for\nall of November?",
  "Greater than or equal to\nNovember 1st,",
  "and less than December 1st.",
  "December 1st at midnight is\nnever a November order.",
  "1.33 million,\nCyber Monday included.",
  "Sending it to the boss now.",
  "Good! For any time range,",
  "start with greater\nthan or equal,",
  "and end with less than\nthe next day.",
];
/** The payoff lines, set at the emphasis size. */
export const EMPHASIS = new Set([PHRASES.length - 2, PHRASES.length - 1]);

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
      (want.includes(bare(w.text)) ||
        want.includes(bare(w.text.trim().split(/\s+/)[0]))),
  );
  if (!hit) throw new Error(`No word "${text}" after ${afterSeconds}s`);
  return hit.startMs / 1000;
};
export const STEMS = take;
