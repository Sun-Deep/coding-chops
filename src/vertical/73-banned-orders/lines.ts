import words from "../../../curriculum/vertical/73-banned-orders/audio/captions/take.json";
import take from "../../../curriculum/vertical/73-banned-orders/audio/take-map.json";
import { FPS } from "../../shared/video/timing";

type Token = { text: string; startMs: number; endMs: number };

/**
 * Captions, broken by hand for meaning and timed by whisper's word times,
 * after `scripts/retime-take-captions.mjs` moved the first words of each line
 * onto the line's measured start.
 *
 * Twelve and two are spelled out as said; 240 stays in figures, as whisper wrote it.
 */
const PHRASES: string[] = [
  "Ravi, I went to delete\ntwelve banned users' orders,",
  "and Postgres says it\ndeleted one million!",
  "That's every order we have.",
  "Tell me you typed\nBEGIN first.",
  "I did. But the banned_users\ntable doesn't even have",
  "a user ID column.\nSo why didn't it fail?",
  "Because a subquery that\ncan't find a column",
  "quietly borrows it from\nthe outer query.",
  "So every order checked its\nown user ID against itself?",
  "Yes, look at the plan.",
  "Inside the subquery, it's\nreading orders.user_id.",
  "Wait, I copied this line from\nthe nightly cleanup job,",
  "and that runs at two\nwithout a BEGIN!",
  "It's run every night\nsince March.",
  "Why hasn't it wiped\nus already?",
  "Because nobody was\nbanned until today,",
  "and an empty list\nmatches nothing.",
  "Tonight, it has\ntwelve names.",
  "Then fix it now!",
  "Put a short table name\nin front of every column.",
  "Okay, now it's an error,",
  "and the hint says I\nprobably meant o.user_id.",
  "Don't take that hint!",
  "It's the same mistake\nagain. You want b.id.",
  "240 orders. Just\nthose twelve users,",
  "and it's committed\nlong before two.",
  "Good. Now run every\nsubquery in that job",
  "on its own,",
  "because if one fails\nalone, it's borrowing.",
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
