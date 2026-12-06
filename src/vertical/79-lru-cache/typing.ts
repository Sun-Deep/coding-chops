/**
 * VR79's timeline, shared by the reel and `scripts/vr79-pace.mjs`, which
 * writes `paced.json` from it.
 *
 * The take is laid out again with room for what the voice does not cover:
 *
 * - a cold open, stem 10 played first over the failing test;
 * - Potato's typing into the stub the problem gives, at a person's pace, each line starting on the word that
 *   names it; where his words run out first, the voice waits;
 * - the two test runs, after stem 9 and after stem 13;
 * - three "your turn" stops after the interviewer's questions, stems 8, 16
 *   and 20, where the viewer gets a three-second count before the answer.
 *
 * Gaps between lines in the take longer than `MAX_GAP` are cut down to it.
 */
export type Word = { text: string; startMs: number; endMs: number };
export type Row = { stem: number; speaker: string; firstWord: string; startS: number; endS: number; text: string };

/** Characters a second while he types, a quick typist's pace. */
export const RATE = 10;
export const BACKSPACE = 0.05;
export const MAX_GAP = 0.27;
/** The cold open: stem 10 starts at `COLD_LEAD`, the rewind takes `REWIND`. */
export const COLD_STEM = 10;
export const COLD_LEAD = 0.25;
export const COLD_HOLD = 0.25;
export const REWIND = 0.5;
/** A "your turn" stop: from the end of the question to the answer. */
export const FREEZE = 2.9;
export const FREEZE_AFTER = [8, 16, 20];
/** A test run: six calls, one every `STEP` seconds. */
export const STEP = 0.4;
export const RUN = 6 * STEP + 0.5;
export const RUN_AFTER = [9, 13];

export const FIRST = [
  "class LRUCache {",
  "  constructor(capacity) {",
  "    this.capacity = capacity;",
  "    this.map = new Map();",
  "  }",
  "  get(key) {",
  "    if (!this.map.has(key)) return -1;",
  "    return this.map.get(key);",
  "  }",
  "  put(key, value) {",
  "    this.map.set(key, value);",
  "    if (this.map.size > this.capacity) {",
  "      const [oldest] = this.map.keys();",
  "      this.map.delete(oldest);",
  "    }",
  "  }",
  "}",
];
export const ANSWER = [
  "class LRUCache {",
  "  constructor(capacity) {",
  "    this.capacity = capacity;",
  "    this.map = new Map();",
  "  }",
  "  get(key) {",
  "    if (!this.map.has(key)) return -1;",
  "    const value = this.map.get(key);",
  "    this.map.delete(key);",
  "    this.map.set(key, value);",
  "    return value;",
  "  }",
  "  put(key, value) {",
  "    this.map.delete(key);",
  "    this.map.set(key, value);",
  "    if (this.map.size > this.capacity) {",
  "      const [oldest] = this.map.keys();",
  "      this.map.delete(oldest);",
  "    }",
  "  }",
  "}",
];

/**
 * The stub the problem gives, as LeetCode and most interview pads do: the class
 * and the three signatures, empty. Lines of `FIRST` shown before he types.
 */
export const STUB = [0, 1, 4, 5, 8, 9, 15, 16];

/** Where an op starts: a word in a stem, or right after the op before. */
export type Anchor = { stem: number; word: string; nth?: number } | null;
export type Op = {
  stage: "first" | "answer";
  /** Index in the stage's lines. */
  line: number;
  text: string;
  /** For a changed line, the old text; `keep` characters stay at each end. */
  was?: string;
  keep: [number, number];
  /** A closing brace the editor puts in by itself when the line above it ends in `{`. */
  auto?: boolean;
  anchor: Anchor;
};

const typed = (stage: Op["stage"], line: number, anchor: Anchor): Op => {
  const text = (stage === "first" ? FIRST : ANSWER)[line];
  return { stage, line, text, keep: [text.length - text.trimStart().length, 0], anchor };
};
const auto = (stage: Op["stage"], line: number): Op => ({ ...typed(stage, line, null), auto: true });

/** Every edit, in the order he makes it. */
export const OPS: Op[] = [
  typed("first", 2, { stem: 5, word: "keeps" }),
  typed("first", 3, { stem: 5, word: "empty" }),
  typed("first", 6, { stem: 6, word: "checks" }),
  typed("first", 7, { stem: 6, word: "otherwise" }),
  typed("first", 10, { stem: 7, word: "sets" }),
  typed("first", 11, { stem: 7, word: "if" }),
  auto("first", 14),
  typed("first", 12, { stem: 7, word: "delete" }),
  typed("first", 13, null),
  // The fix in get: "return " becomes "const value = ", then three new lines.
  { stage: "answer", line: 7, was: FIRST[7], text: ANSWER[7], keep: [4, "this.map.get(key);".length], anchor: { stem: 12, word: "get" } },
  typed("answer", 8, { stem: 12, word: "deletes" }),
  typed("answer", 9, { stem: 12, word: "sets" }),
  typed("answer", 10, null),
  // And in put: delete first.
  typed("answer", 13, { stem: 13, word: "deletes" }),
];

/** Seconds an op takes: backspace what goes, type what comes. */
export const opSeconds = (op: Op) => {
  if (op.auto) return 0;
  const [s, e] = op.keep;
  const gone = op.was ? op.was.length - s - e : 0;
  const n = op.text.length - s - e;
  return gone * BACKSPACE + (gone ? 0.2 : 0) + n / RATE;
};

/** Characters of an op typed `x` seconds into its typing, a little uneven like a person. */
export const typedAfter = (x: number, total: number) =>
  Math.max(0, Math.min(total, Math.floor(RATE * x + 0.8 * Math.sin(x * 5.3))));

export type Timed = Op & { at: number; end: number };
export type Edited = Row & { cold?: boolean };

const bare = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, "");

/**
 * Lays the take out. `shift[s]` is how far stem s moves; the cold open is an
 * extra row at the front.
 */
export const pace = (rows: Row[], words: Word[]) => {
  const wordIn = (stem: number, word: string, nth = 1) => {
    const r = rows[stem - 1];
    const hits = words.filter((w) => w.startMs / 1000 >= r.startS - 0.05 && w.startMs / 1000 < r.endS && bare(w.text) === bare(word));
    const hit = hits[nth - 1];
    if (!hit) throw new Error(`No "${word}" (${nth}) in stem ${stem}`);
    return hit.startMs / 1000;
  };
  const cold = rows[COLD_STEM - 1];
  const coldLen = cold.endS - cold.startS;
  const start1 = COLD_LEAD + coldLen + COLD_HOLD + REWIND;
  const shift: number[] = new Array(rows.length + 1).fill(0);
  const timed: Timed[] = [];
  const freezes: Array<{ after: number; at: number }> = [];
  const runs: Array<{ after: number; at: number; version: "first" | "answer" }> = [];
  let offset = start1 - rows[0].startS;
  let prevEnd = -Infinity;
  for (let s = 1; s <= rows.length; s++) {
    shift[s] = offset;
    const r = rows[s - 1];
    // Ops anchored in this stem, each followed by its unanchored ones.
    const idx = OPS.map((o, i) => i).filter((i) => {
      let j = i;
      while (j >= 0 && !OPS[j].anchor) j--;
      return j >= 0 && OPS[j].anchor!.stem === s;
    });
    for (const i of idx) {
      const op = OPS[i];
      const anchor = op.anchor ? wordIn(s, op.anchor.word, op.anchor.nth) + offset : prevEnd;
      const at = op.auto ? prevEnd : Math.max(anchor, prevEnd + (op.anchor ? 0.12 : 0.08));
      const end = at + opSeconds(op);
      timed.push({ ...op, at: +at.toFixed(3), end: +end.toFixed(3) });
      prevEnd = end;
    }
    const end = r.endS + offset;
    const next = rows[s]?.startS ?? r.endS;
    const gap = next - r.endS;
    let wanted = Math.min(gap, MAX_GAP);
    if (idx.length) wanted = Math.max(wanted, prevEnd + 0.35 - end);
    if (RUN_AFTER.includes(s)) {
      const at = Math.max(end, prevEnd) + 0.3;
      runs.push({ after: s, at: +at.toFixed(3), version: s === RUN_AFTER[0] ? "first" : "answer" });
      // The interviewer speaks as the run's verdict lands: after the wrong get(1)
      // on the first run, after the last call on the second.
      wanted = Math.max(wanted, at - end + (s === RUN_AFTER[0] ? 4 * STEP + 0.75 : 6 * STEP + 0.15));
    }
    if (FREEZE_AFTER.includes(s)) {
      freezes.push({ after: s, at: +(end + 0.15).toFixed(3) });
      wanted = Math.max(wanted, 0.15 + FREEZE);
    }
    offset += wanted - gap;
  }
  const edited: Edited[] = [
    { ...cold, startS: COLD_LEAD, endS: +(COLD_LEAD + coldLen).toFixed(3), cold: true },
    ...rows.map((r, i) => ({ ...r, startS: +(r.startS + shift[i + 1]).toFixed(3), endS: +(r.endS + shift[i + 1]).toFixed(3) })),
  ];
  const end = edited[edited.length - 1].endS + 1.6;
  return { edited, shift, timed, freezes, runs, start1: +start1.toFixed(3), coldShift: COLD_LEAD - cold.startS, end: +end.toFixed(3) };
};

/** When each key goes down, for the key track. */
export const opKeys = (op: Timed) => {
  if (op.auto) return [];
  const [s, e] = op.keep;
  const gone = op.was ? op.was.length - s - e : 0;
  const n = op.text.length - s - e;
  const del = gone * BACKSPACE + (gone ? 0.2 : 0);
  const out: number[] = [];
  for (let i = 0; i < gone; i++) out.push(op.at + i * BACKSPACE);
  let last = 0;
  for (let k = 0; k <= Math.ceil((n / RATE) * 60) + 2; k++) {
    const x = k / 60;
    const c = typedAfter(x, n);
    if (c > last) {
      out.push(op.at + del + x);
      last = c;
    }
  }
  return out;
};
