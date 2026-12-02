import words from "../../../curriculum/vertical/78-url-shortener/audio/captions/take.json";
import take from "../../../curriculum/vertical/78-url-shortener/audio/take-map.json";
import { FPS } from "../../shared/video/timing";

type Token = { text: string; startMs: number; endMs: number };

/**
 * Captions, broken by hand for meaning and timed by whisper's word times,
 * after `scripts/retime-take-captions.mjs`. The verdict is set large.
 */
const PHRASES: string[] = [
  "Design a URL shortener, like Bitly,",
  "for 100 million new\nlinks a month. Go.",
  "Easy! I hash the long URL\nwith MD5",
  "and keep the first seven\ncharacters as the short code.",
  "Two different links,\nsame seven characters.",
  "Then what?",
  "That's so unlikely it'll\nbasically never happen.",
  "We hashed 10 million links.",
  "The first clash came\nat link 27,000,",
  "and 184,000 clashed in total.",
  "Okay, no hashing then.",
  "A counter gives every new\nlink the next number,",
  "written in base 62.",
  "How long until the codes\nneed an eighth character?",
  "62 to the seventh is\nthree and a half trillion.",
  "At 100 million a month,\nthat's about 3,000 years.",
  "Your counter lives on one database,\nand every new link asks it.",
  "It goes down.",
  "Then each server grabs a\nblock of a million numbers,",
  "so it asks 100 times a month,\nnot 100 million.",
  "Last one.",
  "Do you redirect with\na 301 or a 302?",
  "A 302.",
  "A 301 gets cached by the browser,",
  "and then we never see the\nclicks we're supposed to count.",
  "That's the answer I wanted.",
  "Every choice came\nwith a reason.",
];
/** The verdict, set at the emphasis size. */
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
