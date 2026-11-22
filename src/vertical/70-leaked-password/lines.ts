import words from "../../../curriculum/vertical/70-leaked-password/audio/captions/take.json";
import take from "../../../curriculum/vertical/70-leaked-password/audio/take-map.json";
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
  "Ravi! I just pushed the\ndatabase password",
  "to GitHub. I deleted it,",
  "so we're fine, right?",
  "No, deleting it just\nmade a new commit,",
  "and the old one\nstill has it.",
  "Who's going to dig through\nold commits for one line?",
  "Nobody has to dig.",
  "One command finds\nit in a second. Look.",
  "Okay, then I'll squash\nthem and force push,",
  "so it's really gone.",
  "It's off main, but\nSam pulled this morning,",
  "so his laptop\nstill has it.",
  "Wait, so anyone who saw it",
  "can get into our\ndatabase right now?",
  "Yeah, a Toyota key like that",
  "sat on GitHub for\nalmost five years,",
  "with nearly three hundred\nthousand emails behind it.",
  "Oh no, so what do I do?",
  "Change the password\nright now,",
  "then every copy out\nthere is useless.",
  "Done. So how do I stop\nthis from happening again?",
  "Put .env in\nyour gitignore,",
  "and git acts like\nthe file isn't there.",
  "But my app needs that file.",
  "Is it still on my laptop?",
  "Yep, it stays right there.",
  "It just never goes\nto GitHub again.",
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
