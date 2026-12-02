import words from "../../../curriculum/vertical/75-half-price/audio/captions/take.json";
import take from "../../../curriculum/vertical/75-half-price/audio/take-map.json";
import { FPS } from "../../shared/video/timing";

type Token = { text: string; startMs: number; endMs: number };

/**
 * Captions, broken by hand for meaning and timed by whisper's word times,
 * after `scripts/retime-take-captions.mjs` moved the first words of each line
 * onto the line's measured start. No caption line runs past 27 characters.
 */
const PHRASES: string[] = [
  "Potato, every shoe in our\nstore just went half price!",
  "Every shoe?",
  "The Black Friday sale was\nonly for Nike shoes",
  "and Nike bags.",
  "That's what I wrote!",
  "Category is shoes or\ncategory is bags,",
  "and brand is Nike.",
  "But SQL does AND before OR,",
  "the way you multiply\nbefore you add.",
  "So it read every shoe,\nor Nike bags.",
  "It changed over two\nthousand prices,",
  "and people are buying\nthem right now!",
  "I'll add brackets and\nrun it again.",
  "Don't!",
  "Every Nike item is\nalready half price,",
  "so running it again halves\nthem a second time.",
  "So that $130 Nike would\nsell for $32.50.",
  "Put every price back from\nlast night's backup first,",
  "and then run the sale\nonce, with brackets.",
  "Okay, every price is back,",
  "and the sale changed 360,",
  "only Nike shoes\nand Nike bags.",
  "And the 41 orders people",
  "already placed at\nhalf price?",
  "We keep them.",
  "Losing $2,200 is better\nthan 41 angry customers",
  "on Black Friday.",
  "Good.",
  "From now on, any WHERE\nwith an OR in it",
  "gets brackets,\neven when you're sure.",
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
      (want.includes(bare(w.text)) ||
        want.includes(bare(w.text.trim().split(/\s+/)[0]))),
  );
  if (!hit) throw new Error(`No word "${text}" after ${afterSeconds}s`);
  return hit.startMs / 1000;
};
export const STEMS = take;
