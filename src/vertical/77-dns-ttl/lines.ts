import words from "../../../curriculum/vertical/77-dns-ttl/audio/captions/take.json";
import take from "../../../curriculum/vertical/77-dns-ttl/audio/take-map.json";
import { FPS } from "../../shared/video/timing";

type Token = { text: string; startMs: number; endMs: number };

/**
 * Captions, broken by hand for meaning and timed by whisper's word times,
 * after `scripts/retime-take-captions.mjs`. The habit line is set large.
 */
const PHRASES: string[] = [
  "Potato, I moved our shop\nto a new server,",
  "and half our customers\ncan't reach it!",
  "Can't reach it? Did you already\nswitch the old server off?",
  "Yes! I changed our DNS to the\nnew address an hour ago,",
  "so the old one isn't needed.",
  "Customers don't ask our\nDNS every time.",
  "Their internet provider asks once,",
  "writes the address down,",
  "and keeps it as long\nas the TTL says.",
  "Our TTL is 86,400 seconds.",
  "That's a whole day!",
  "So anyone whose provider\nasked yesterday",
  "keeps the old address\nuntil tomorrow.",
  "Then I'll change the TTL\nto 60 seconds right now!",
  "Too late.",
  "The TTL is written on the\ncopy they already saved,",
  "and that copy still says a day.",
  "So we just lose a whole\nday of customers?",
  "No. Turn the old server back on,",
  "and pass everything it gets\nto the new one",
  "until the last copy runs out.",
  "It's back, and orders\nare coming in again.",
  "So how do I move next time?",
  "Set the TTL to 60\nseconds a day before.",
  "Then the old address is forgotten\none minute after you move.",
];
/** The habit, set at the emphasis size. */
export const EMPHASIS = new Set([PHRASES.length - 2]);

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
