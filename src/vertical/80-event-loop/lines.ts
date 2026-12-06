import words from "../../../curriculum/vertical/80-event-loop/audio/captions/edit.json";
import rows from "../../../curriculum/vertical/80-event-loop/audio/edit-map.json";
import { FPS } from "../../shared/video/timing";

type Token = { text: string; startMs: number; endMs: number };
export type Row = { stem: number; speaker: string; startS: number; endS: number; text: string; cold?: boolean };

/**
 * Captions, broken by hand for meaning and timed by whisper's word times on
 * the edited timeline (`scripts/vr80-pace.mjs`).
 */
const PHRASES: string[] = [
  "Front-end round, no laptop.",
  "Read these four lines and tell me\nexactly what they print, in order.",
  "A and D first,\nbecause they're plain code.",
  "Then B, since its timer is zero",
  "and it was scheduled\nbefore the promise.",
  "And C, last.",
  "Here's what Node actually prints.",
  "A, D, C, B.",
  "So why did C beat a\nzero millisecond timer?",
  "Oh, because they wait\nin different queues.",
  "The timer's callback\ngoes in the task queue,",
  "but a promise's then goes\nin the microtask queue.",
  "And when the call stack is empty,",
  "the event loop runs\nevery microtask first",
  "and only then takes the next task.",
  "So C jumps ahead of B.",
  "So what does zero milliseconds\nactually promise you?",
  "Only that it won't run sooner.",
  "In our run, a zero timer\ntook about a millisecond",
  "and it still waits for the\nstack and every microtask.",
  "Next one, with an async\nfunction this time.",
  "What prints?",
  "One first, because calling\nan async function",
  "runs it straight away\nuntil the first await.",
  "The await puts the rest\nin the microtask queue.",
  "So four prints, then two,",
  "and the timer's three comes last.",
  "One, four, two, three. Right.",
  "Last one, and this is\nthe one that sinks people.",
  "A microtask keeps queuing\nanother microtask.",
  "When does the timer run?",
  "Not until the microtask\nqueue is empty,",
  "because the loop always\ndrains it before a task.",
  "10 million of them held a\nzero millisecond timer",
  "for 400 milliseconds,",
  "and in a browser,\nthe page can't even repaint.",
  "Good. Plenty of people\nmemorized the order,",
  "but you explained the queues,",
  "and that's what I'm\nactually grading.",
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
