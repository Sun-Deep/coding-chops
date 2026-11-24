import words from "../../../curriculum/vertical/72-hr-bot/audio/captions/take.json";
import take from "../../../curriculum/vertical/72-hr-bot/audio/take-map.json";
import { FPS } from "../../shared/video/timing";

type Token = { text: string; startMs: number; endMs: number };

/**
 * Captions, broken by hand for meaning and timed by whisper's word times,
 * after `scripts/retime-take-captions.mjs` moved the first words of each line
 * onto the line's measured start.
 *
 * Numbers stay in words, as they are said; the screen shows the figures.
 */
const PHRASES: string[] = [
  "Ravi, my HR bot just told",
  "the intern his\nmanager's salary!",
  "The one you sent to all four\nhundred people this morning?",
  "Yes, but my prompt tells it\nnever to share salaries!",
  "Your search handed it\nthe salary sheet,",
  "because that was the closest\nmatch to his question.",
  "Then I'll make the\nprompt stricter.",
  "Look, now it refuses!",
  "Look under the answer.",
  "Your sources box\nstill shows his row.",
  "So it leaked before the\nmodel even answered?",
  "Yes, the search doesn't\nknow who's asking,",
  "and a prompt is\nonly a request.",
  "Then how is the bot\nsupposed to know",
  "the intern can't\nopen that file?",
  "Copy each file's permissions\nonto every piece of it,",
  "and only search what\ntheir login can open.",
  "Okay, the intern\ngets nothing now.",
  "But Priya left HR last\nweek and still sees it!",
  "Because your index\ncopied the permissions",
  "on the day you built it,",
  "and nobody told it she moved.",
  "So when someone's access\nchanges, the index",
  "has to change too?",
  "Right away.",
  "Or check the real file\non every question,",
  "which is slower, but\nnever out of date.",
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
