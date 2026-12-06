import words from "../../../curriculum/vertical/79-lru-cache/audio/captions/edit.json";
import rows from "../../../curriculum/vertical/79-lru-cache/audio/edit-map.json";
import { FPS } from "../../shared/video/timing";

type Token = { text: string; startMs: number; endMs: number };
export type Row = { stem: number; speaker: string; startS: number; endS: number; text: string; cold?: boolean };

/**
 * Captions, broken by hand for meaning and timed by whisper's word times on
 * the edited timeline (`scripts/vr79-pace.mjs`). The cold open is first.
 */
const PHRASES: string[] = [
  "Then why does get(1)\ncome back as minus 1?",
  "Okay, coding round.",
  "Build an LRU cache\nwith a fixed capacity,",
  "where get and put both\nrun in constant time.",
  "Before I write anything,\ncan I check one rule?",
  "When it's full, I throw out the\nkey that was used longest ago.",
  "But does reading a key\nwith get count as using it?",
  "Good question.",
  "Yes, a get counts,",
  "so the key you just read\nbecomes the newest one.",
  "Then I'll use a JavaScript Map,",
  "because a Map remembers\nthe order its keys went in,",
  "so the first key in it\nis always the oldest.",
  "The class takes a capacity,\nkeeps it,",
  "and starts with an empty Map.",
  "Get checks whether the\nkey is in the Map.",
  "If it isn't, it returns minus one,\nlike the problem asks,",
  "and otherwise it\nreturns the value.",
  "Put sets the value,",
  "and if that makes the Map\nbigger than the capacity,",
  "I delete the oldest key.",
  "The square brackets take just\nthe first key the Map gives back.",
  "Let's run it with\na capacity of 2.",
  "Put 1, put 2, get 1,\nthen put 3.",
  "Which key should be gone?",
  "2, because we just read 1,",
  "so 2 is the oldest.",
  "Then why does get(1)\ncome back as minus 1?",
  "Oh, my get reads the value\nbut never moves the key.",
  "Setting a key that's already\nin a Map keeps its old place,",
  "so 1 still looked like the\noldest when 3 came in.",
  "So get deletes the key\nand sets it again,",
  "which moves it to the\nback as the newest.",
  "And put deletes the\nkey first as well,",
  "so updating a key also\nmakes it the newest.",
  "That passes.",
  "2 is gone, and 1 stays.",
  "So what does a get\ncost you now?",
  "Constant time on average.",
  "A Map finds a key by its hash,",
  "so even with a million keys,",
  "a get takes a fraction\nof a microsecond.",
  "But an array would have\nto search for the key",
  "and shift everything after it.",
  "Now say your language's hash\nmap doesn't keep order.",
  "What do you build instead?",
  "A hash map from each\nkey to a node,",
  "and the nodes in a\ndoubly linked list,",
  "with the newest at the head\nand the oldest at the tail.",
  "Why doubly linked?",
  "A single link uses less memory.",
  "To take a node out of the middle,",
  "I have to point the\nnode before it past it.",
  "With one link, I'd walk the\nlist to find that node,",
  "and get wouldn't be\nconstant anymore.",
  "And when you evict the tail,",
  "how do you know which key\nto delete from the map?",
  "The node stores its key\nas well as its value,",
  "so the tail tells me\nwhich key to remove.",
  "That's the detail\nmost people miss.",
  "You checked the rules\nbefore you coded,",
  "and when the test failed,\nyou found the reason",
  "instead of guessing.",
  "You're through to\nthe next round.",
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
