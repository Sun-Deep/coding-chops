import words from "../../../curriculum/vertical/65-force-push/audio/captions/take.json";
import take from "../../../curriculum/vertical/65-force-push/audio/take-map.json";
import { FPS } from "../../shared/video/timing";

type Token = { text: string; startMs: number; endMs: number };

/**
 * Captions, broken by hand for meaning and timed by whisper's word times.
 *
 * The take is one file and the transcription covers all of it, so every word
 * time is already a time in the film. Each phrase starts on the frame its
 * first word is spoken and holds until the next phrase takes over.
 */
const PHRASES: string[] = [
  "Bao, I just deleted a whole\nweek of work for five people,",
  "and none of them know yet.",
  "Okay, what did you type?",
  "git push --force,",
  "but it printed the old hash,",
  "so I'll push it back\nbefore anyone notices.",
  "It says that commit\ndoesn't exist,",
  "but it's right there\non the screen.",
  "Because you haven't\npulled since Monday!",
  "You only have its name,\nnot the commit!",
  "Then I'll ask the team\nto push it back.",
  "Don't, because\nthey'll pull first,",
  "and with rebase on,",
  "git rewrites their copy\nto match yours.",
  "It's too late.",
  "Jun already pulled.",
  "His week is gone\nfrom his main,",
  "and Ana's next.",
  "Tell Ana to stop,",
  "because I pulled at nine",
  "and haven't left\nthis bath since.",
  "Read me the hash.",
  "7e70522",
  "That's exactly where I am!",
  "There, all 47 are back,",
  "minus your fix.",
  "Next time,\nuse force with lease,",
  "because it refuses\nif anyone pushed",
  "since you last fetched.",
  "Why are you\nchanging the sign?",
  "Nobody lost anything.",
  "Heh, my bath went cold.",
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
  out[0].from = 0;
  return out.map((line, i) => ({
    ...line,
    to: out[i + 1]?.from ?? toFrame(last.endS + 0.6),
  }));
};

export const LINES = build();
export const VOICE_END = toFrame(last.endS);
/** When a word is spoken, in frames, for cues that land on the voice. */
export const wordFrame = (text: string, afterSeconds = 0) => {
  const hit = (words as Token[]).find(
    (w) => w.startMs / 1000 >= afterSeconds && bare(w.text) === bare(text),
  );
  if (!hit) throw new Error(`No word "${text}" after ${afterSeconds}s`);
  return toFrame(hit.startMs / 1000);
};
export const STEMS = take;
