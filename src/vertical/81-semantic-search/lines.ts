import words from "../../../curriculum/vertical/81-semantic-search/audio/captions/edit.json";
import rows from "../../../curriculum/vertical/81-semantic-search/audio/edit-map.json";
import { FPS } from "../../shared/video/timing";

type Token = { text: string; startMs: number; endMs: number };
export type Row = { stem: number; speaker: string; startS: number; endS: number; text: string; cold?: boolean };

/**
 * Captions, broken by hand for meaning and timed by whisper's word times on
 * the edited timeline (`scripts/vr81-pace.mjs`).
 */
const PHRASES: string[] = [
  "AI round.",
  "Our help center search\nis keyword based.",
  "A customer types,\n\u201cyou took my money twice,\u201d",
  "and gets zero results,",
  "even though we have an\narticle about duplicate payments.",
  "How would you fix it?",
  "Keyword search only matches words,",
  "and that article never says\ntook, money or twice.",
  "So I'd turn every article\nand every query into an embedding,",
  "a list of numbers where similar\nmeanings land close together,",
  "and return the closest ones.",
  "Close how? How do you\nactually compare two of them?",
  "Cosine similarity,\nwhich is the angle between them.",
  "With a small open model, the\nduplicate payments article scored 0.35,",
  "the highest of all 24.",
  "Fine for 24 articles.",
  "We have a million chunks.",
  "Do you compare every\nsearch against all of them?",
  "Not on every search.",
  "One query against a million vectors\ntook a quarter of a second",
  "on one core in our test.",
  "So I'd use an approximate\nindex like HNSW,",
  "which only checks a small part of the\ndata and gives up a little accuracy.",
  "Last one.",
  "A customer searches for\nthe error code E1042.",
  "What does your search return?",
  "Probably the wrong article.",
  "The model splits the code\ninto pieces like E, 10 and 42,",
  "so E1024 looked closer,\nand the right one came third.",
  "So I'd run keyword search\nand vector search together",
  "and merge the two rankings.",
  "Exact codes win on keywords,\nand meaning wins on vectors.",
  "Good. Most candidates\nstop at embeddings,",
  "and you found exactly\nwhere they break.",
];
/** The verdict, set at the emphasis size. */
export const EMPHASIS = new Set([PHRASES.length - 1]);

const bare = (text: string) => text.toLowerCase().replace(/[^a-z0-9]/g, "");
const toFrame = (seconds: number) => Math.round(seconds * FPS);
export const ROWS = rows as Row[];
const last = ROWS[ROWS.length - 1];

const build = () => {
  const tokens = words as Token[];
  const out: Array<{ from: number; to: number; text: string; endS: number }> = [];
  let at = 0;
  for (const phrase of PHRASES) {
    const wanted = bare(phrase).length;
    const first = tokens[at];
    if (!first) throw new Error(`Caption ran out of words at "${phrase}"`);
    let have = "";
    while (at < tokens.length && have.length < wanted) {
      have += bare(tokens[at].text);
      at += 1;
    }
    if (have !== bare(phrase)) throw new Error(`Caption "${phrase}" does not match "${have}"`);
    out.push({ from: toFrame(first.startMs / 1000), to: 0, text: phrase, endS: tokens[at - 1].endMs / 1000 });
  }
  if (at !== tokens.length) throw new Error("Captions left words unshown");
  // A phrase holds until the next starts, unless there is a long pause: then it
  // goes 0.6 s after its last word, so a "your turn" stop is not under a caption.
  return out.map((line, i) => {
    const next = out[i + 1]?.from ?? toFrame(last.endS + 0.9);
    const hold = toFrame(line.endS + 0.6);
    return { from: line.from, text: line.text, to: Math.min(next, Math.max(hold, line.from + 12)) };
  });
};

export const LINES = build();
export const VOICE_END = toFrame(last.endS);
/** Stem n on the edited timeline (not the cold open). */
export const S = (n: number) => ROWS.find((r) => r.stem === n && !r.cold)!.startS;
export const E = (n: number) => ROWS.find((r) => r.stem === n && !r.cold)!.endS;
/** When a word is spoken, in seconds, the first time at or after `afterSeconds`. */
export const wordAt = (text: string, afterSeconds = 0) => {
  const want = bare(text);
  const hit = (words as Token[]).find((w) => w.startMs / 1000 >= afterSeconds - 0.05 && bare(w.text) === want);
  if (!hit) throw new Error(`No word "${text}" after ${afterSeconds}s`);
  return hit.startMs / 1000;
};
