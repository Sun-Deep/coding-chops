import type { CSSProperties, ReactNode } from "react";
import { Easing, interpolate } from "remotion";
import run from "../../../curriculum/vertical/79-lru-cache/runs/lru-01.json";
import { theme } from "../../shared/brand/theme";
import { ACCENT } from "../../shared/vertical/palette";
import { E, S, wordAt } from "./lines";
import paced from "./paced.json";
import { ANSWER, BACKSPACE, FIRST, REWIND, STEP, STUB, typedAfter, type Timed } from "./typing";

/**
 * The picture for VR79, the LRU cache interview. One hero object runs through
 * it: the shelf, which is the Map's key order, oldest on the left. It explains
 * the rule, the Map, both test runs and the bug. Around it:
 *
 * - the editor, where Potato types into the problem's stub;
 * - the cost chart, from our run;
 * - the hash map and doubly linked list of the follow-up;
 * - three "your turn" stops with a three-second count;
 * - the interviewer's signal needle, top right, which ends as the verdict.
 *
 * Orange is what breaks: the evicted key, the wrong result, the array's cost,
 * the walk a single link needs. Every number is from `runs/lru-01.json`.
 *
 * Layout: mark 190, headline 248, the row under it 352, the board 420 to
 * 1230, captions on the baseline 1460. Below y 1000 nothing crosses x 930.
 */

// Time --------------------------------------------------------------------------------

const P = paced as unknown as {
  end: number;
  start1: number;
  freezes: Array<{ after: number; at: number }>;
  runs: Array<{ after: number; at: number; version: "first" | "answer" }>;
  typed: Timed[];
};
export const END = P.end;
const W = (word: string, after: number) => wordAt(word, after);
const RUN1 = P.runs[0].at;
const RUN2 = P.runs[1].at;
const FREEZES = P.freezes.map((f) => f.at);
const TYPED = P.typed;

export const B = {
  rewind: P.start1 - REWIND,
  start: P.start1,
  constant: W("constant", S(1)),
  throw: W("throw", S(2)),
  reading: W("reading", S(2)),
  good: S(3),
  newest3: W("newest", S(3)),
  map4: W("map", S(4)),
  order4: W("order", S(4)),
  first4: W("first", S(4)),
  oldest4: W("oldest", S(4)),
  editor: S(5) - 0.15,
  p1: W("put", S(8)),
  p2: W("put", W("put", S(8)) + 0.1),
  g1: W("get", S(8)),
  p3: W("put", W("get", S(8)) + 0.1),
  gone8: W("gone", S(8)),
  two9: S(9),
  why10: S(10),
  never11: W("never", S(11)),
  setting11: W("setting", S(11)),
  came11: W("came", S(11)),
  fix: S(12) - 0.3,
  passes: S(14),
  gone14: W("gone", S(14)),
  cost14: W("cost", S(14)),
  hash15: W("hash", S(15)),
  million15: W("million", S(15)),
  array15: W("array", S(15)),
  shift15: W("shift", S(15)),
  follow: S(16),
  order16: W("order", S(16)),
  hashmap17: W("hashmap", S(17)),
  node17: W("node", S(17)),
  doubly17: W("doubly", S(17)),
  head17: W("head", S(17)),
  tail17: W("tail", S(17)),
  why18: S(18),
  single18: W("single", S(18)),
  middle19: W("middle", S(19)),
  past19: W("past", S(19)),
  one19: W("link", S(19)),
  walk19: W("walk", S(19)),
  constant19: W("constant", S(19)),
  evict20: W("evict", S(20)),
  delete20: W("delete", S(20)),
  stores21: W("stores", S(21)),
  remove21: W("remove", S(21)),
  verdict: S(22),
  checked22: W("checked", S(22)),
  reason22: W("reason", S(22)),
  round22: W("round", S(22)),
};

/** When each picture is up: [from, to]. */
export const SCENES = {
  cold: [0, B.rewind + 0.25] as const,
  problem: [B.start, S(2)] as const,
  rule: [S(2), S(4)] as const,
  mapIdea: [S(4), B.editor] as const,
  editor1: [B.editor, S(8)] as const,
  test1: [S(8), B.fix] as const,
  editor2: [B.fix, RUN2 - 0.25] as const,
  test2: [RUN2 - 0.25, S(15)] as const,
  cost: [S(15), S(16)] as const,
  list: [S(16), B.verdict] as const,
  verdict: [B.verdict, 999] as const,
};

const OUT = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) } as const;
const BACK = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.34, 1.45, 0.64, 1) } as const;
export const rise = (t: number, a: number, len = 0.3) => interpolate(t, [a, a + len], [0, 1], OUT);
const pop = (t: number, a: number, len = 0.35) => interpolate(t, [a, a + len], [0, 1], BACK);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const pulse = (t: number, a: number, len = 0.7) => (t < a || t > a + len ? 0 : Math.sin((Math.PI * (t - a)) / len));
/** How visible a scene is: in over 0.3 s at its start, out over 0.25 s before its end. */
const on = (t: number, [a, b]: readonly [number, number]) => rise(t, a - 0.1, 0.3) * (1 - rise(t, b - 0.25, 0.25));

// Colours and type ----------------------------------------------------------------------

export const INK = "#F2F2F4";
export const DIM = "#8B8B93";
const PANEL = "#15171D";
const EDGE = "#2A2C34";
const PANE = "#0E0F13";
export const MONO: CSSProperties = { fontFamily: theme.monoFamily, fontVariantLigatures: "none", fontFeatureSettings: '"liga" 0, "calt" 0' };
const n = (v: number) => v.toLocaleString("en-US");
/** The editor's colours by kind. None of them is the orange. */
const SYNTAX = {
  plain: "#D6D6DE",
  keyword: "#C792EA",
  type: "#5ED3C6",
  call: "#82AAFF",
  number: "#D7BAFF",
  comment: "#6B7080",
};
const TOKEN = /(\/\/.*$)|\b(class|constructor|return|const|if|new|this)\b|\b([A-Z][A-Za-z]*)\b|\b([a-zA-Z_]\w*)(?=\()|(-?\b\d+)\b/g;
const KINDS = ["comment", "keyword", "type", "call", "number"] as const;

const Code: React.FC<{ text: string }> = ({ text }) => {
  const out: ReactNode[] = [];
  let at = 0;
  for (const m of text.matchAll(TOKEN)) {
    const i = m.index ?? 0;
    if (i > at) out.push(<span key={`p${at}`} style={{ color: SYNTAX.plain }}>{text.slice(at, i)}</span>);
    const kind = KINDS[m.slice(1).findIndex((g) => g !== undefined)];
    out.push(<span key={`t${i}`} style={{ color: SYNTAX[kind] }}>{m[0]}</span>);
    at = i + m[0].length;
  }
  if (at < text.length) out.push(<span key={`p${at}`} style={{ color: SYNTAX.plain }}>{text.slice(at)}</span>);
  return <>{out}</>;
};

const Label: React.FC<{ x: number; y: number; w?: number; children: ReactNode; colour?: string; size?: number; opacity?: number; align?: "left" | "center" | "right" }> = ({
  x,
  y,
  w = 300,
  children,
  colour = DIM,
  size = 26,
  opacity = 1,
  align = "center",
}) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, textAlign: align, ...MONO, fontSize: size, color: colour, opacity, whiteSpace: "nowrap" }}>{children}</div>
);

// The shelf: the Map's key order, oldest on the left ------------------------------------

type Frame = { t: number; order: number[]; lit?: number | null; hot?: number | null; clear?: boolean };

const SLOT = 224;
const BOX = 196;
const slotX = (i: number, slots: number) => 540 + (i - (slots - 1) / 2) * SLOT;

const Shelf: React.FC<{ t: number; frames: Frame[]; slots: number; y: number; ghost?: { from: number; at: number } | null; labels?: number }> = ({
  t,
  frames,
  slots,
  y,
  ghost,
  labels = 1,
}) => {
  let c = 0;
  for (let i = 0; i < frames.length; i++) if (frames[i].t <= t) c = i;
  const cur = frames[c];
  const prev = frames[Math.max(0, c - 1)];
  const k = c === 0 ? 1 : interpolate(t, [cur.t, cur.t + 0.38], [0, 1], OUT);
  const keys = new Set([...cur.order, ...(c > 0 ? prev.order : [])]);
  return (
    <>
      {Array.from({ length: slots }, (_, i) => (
        <div
          key={`slot${i}`}
          style={{
            position: "absolute",
            left: slotX(i, slots) - BOX / 2 - 8,
            top: y - 8,
            width: BOX + 16,
            height: BOX + 16,
            borderRadius: 26,
            border: `3px dashed #3A3D47`,
          }}
        />
      ))}
      <Label x={slotX(0, slots) - 150} y={y + BOX + 22} opacity={labels * (ghost ? 1 - rise(t, ghost.at, 0.3) : 1)}>
        oldest
      </Label>
      <Label x={slotX(slots - 1, slots) - 150} y={y + BOX + 22} opacity={labels * (ghost ? 1 - rise(t, ghost.at, 0.3) : 1)}>
        newest
      </Label>
      {[...keys].map((key) => {
        const ci = cur.order.indexOf(key);
        const pi = c > 0 ? prev.order.indexOf(key) : ci;
        const gone = ci < 0;
        const isNew = pi < 0;
        const x0 = isNew ? slotX(slots, slots) + 40 : slotX(pi, slots);
        const x1 = gone ? slotX(pi, slots) : slotX(ci, slots);
        const x = lerp(x0, x1, k);
        const dy = gone && !cur.clear ? 190 * k * k : 0;
        const opacity = gone ? 1 - k : isNew ? k : 1;
        const lit = cur.lit === key;
        const hot = cur.hot === key || (gone && !cur.clear);
        const glow = lit ? 0.6 + 0.4 * Math.cos((t - cur.t) * 6) : 0;
        return (
          <div
            key={key}
            style={{
              position: "absolute",
              left: x - BOX / 2,
              top: y + dy,
              width: BOX,
              height: BOX,
              borderRadius: 22,
              background: PANEL,
              border: `5px solid ${hot ? ACCENT : lit ? INK : "#3A3D47"}`,
              boxShadow: lit ? `0 0 ${36 * glow}px rgba(242,242,244,${0.45 * glow})` : hot ? `0 0 30px rgba(255,122,51,0.35)` : undefined,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              ...MONO,
              fontSize: 112,
              fontWeight: 800,
              color: hot ? ACCENT : INK,
              opacity,
            }}
          >
            {key}
          </div>
        );
      })}
      {ghost
        ? (() => {
            const g = rise(t, ghost.at, 0.4);
            const x0 = slotX(ghost.from, slots);
            const x1 = slotX(slots - 1, slots);
            return (
              <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, opacity: g }}>
                <path
                  d={`M ${x0} ${y + BOX + 14} C ${x0} ${y + BOX + 120}, ${x1} ${y + BOX + 120}, ${x1} ${y + BOX + 14}`}
                  stroke={ACCENT}
                  strokeWidth={6}
                  strokeDasharray="14 12"
                  fill="none"
                />
                <g transform={`translate(${(x0 + x1) / 2} ${y + BOX + 98})`}>
                  <line x1={-18} y1={-18} x2={18} y2={18} stroke={ACCENT} strokeWidth={8} strokeLinecap="round" />
                  <line x1={18} y1={-18} x2={-18} y2={18} stroke={ACCENT} strokeWidth={8} strokeLinecap="round" />
                </g>
              </svg>
            );
          })()
        : null}
    </>
  );
};

const CallTag: React.FC<{ t: number; at: number; y: number; children: ReactNode; hot?: boolean }> = ({ t, at, y, children, hot }) => (
  <div
    style={{
      position: "absolute",
      left: 96,
      width: 888,
      top: y,
      textAlign: "center",
      ...MONO,
      fontSize: 52,
      fontWeight: 800,
      color: hot ? ACCENT : INK,
      opacity: rise(t, at, 0.25),
      transform: `scale(${0.85 + 0.15 * pop(t, at, 0.35)})`,
    }}
  >
    {children}
  </div>
);

// 1: the problem ----------------------------------------------------------------------

const Problem: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.problem);
  if (k <= 0) return null;
  const o1 = pop(t, B.constant - 0.1, 0.4);
  const sig = (y: number, text: string, at: number) => (
    <div style={{ position: "absolute", left: 150, width: 760, top: y, display: "flex", alignItems: "center", justifyContent: "space-between", opacity: rise(t, at, 0.3) }}>
      <span style={{ ...MONO, fontSize: 52, fontWeight: 700, color: INK }}>
        <Code text={text} />
      </span>
      <span
        style={{
          ...MONO,
          fontSize: 44,
          fontWeight: 800,
          color: INK,
          border: `4px solid ${INK}`,
          borderRadius: 16,
          padding: "6px 18px",
          opacity: o1,
          transform: `scale(${0.6 + 0.4 * o1}) rotate(${-6 * (1 - o1)}deg)`,
        }}
      >
        O(1)
      </span>
    </div>
  );
  return (
    <div style={{ opacity: k }}>
      <Shelf t={t} y={470} slots={4} labels={0} frames={[{ t: 0, order: [5, 8, 2] }]} />
      <Label x={96} y={700} w={888} size={28} opacity={rise(t, B.start + 2.2, 0.4)}>
        fixed capacity
      </Label>
      {sig(800, "get(key)", B.start + 3.0)}
      {sig(920, "put(key, value)", B.start + 3.3)}
    </div>
  );
};

// 2: the rule, and 3: the Map remembers order ---------------------------------------------

const Rule: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.rule);
  if (k <= 0) return null;
  const frames: Frame[] = [
    { t: 0, order: [1, 2, 3] },
    { t: B.throw + 0.2, order: [2, 3, 4], lit: 4 },
    { t: B.reading, order: [2, 3, 4], lit: 2 },
    { t: B.newest3 - 0.2, order: [3, 4, 2], lit: 2 },
  ];
  const tag = t < B.reading ? "put(4, 4)" : "get(2)";
  const tagAt = t < B.reading ? B.throw : B.reading;
  return (
    <div style={{ opacity: k }}>
      <CallTag t={t} at={tagAt} y={520}>
        {tag}
        {t >= B.reading && t < B.good ? <span style={{ color: DIM }}> ?</span> : null}
      </CallTag>
      <Shelf t={t} y={680} slots={3} frames={frames} />
      <Label x={96} y={1010} w={834} size={32} colour={INK} opacity={rise(t, B.newest3 - 0.2, 0.4)}>
        reading a key makes it the newest
      </Label>
    </div>
  );
};

const MapIdea: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.mapIdea);
  if (k <= 0) return null;
  const a = B.order4;
  const frames: Frame[] = [
    { t: 0, order: [] },
    { t: B.map4 + 0.3, order: [7] },
    { t: a + 0.1, order: [7, 4] },
    { t: a + 0.6, order: [7, 4, 9] },
    { t: B.first4, order: [7, 4, 9], lit: 7 },
  ];
  return (
    <div style={{ opacity: k }}>
      <CallTag t={t} at={B.map4 - 0.1} y={520}>
        <Code text="new Map()" />
      </CallTag>
      <Shelf t={t} y={680} slots={3} frames={frames} />
      <Label x={96} y={1010} w={834} size={32} colour={INK} opacity={rise(t, B.oldest4 - 0.2, 0.4)}>
        first key in = oldest
      </Label>
    </div>
  );
};

// The editor --------------------------------------------------------------------------

const FS = 31;
const LH = 41;
const EX = 96;
const EW = 834;
const ETOP = 420;

type EdLine = { no: number; text: string; caret?: boolean; fresh?: number; changed?: boolean };

/** What the editor shows at `t`: the stub, then the typed lines; the fix on the answer. */
const editorLines = (t: number, stage: "first" | "answer"): EdLine[] => {
  const src = stage === "first" ? FIRST : ANSWER;
  const ops = new Map(TYPED.filter((o) => o.stage === stage).map((o) => [o.line, o]));
  const out: EdLine[] = [];
  src.forEach((text, i) => {
    const op = ops.get(i);
    if (stage === "first" && !op && !STUB.includes(i)) return;
    if (!op) {
      out.push({ no: i + 1, text });
      return;
    }
    if (t < op.at) {
      if (op.was !== undefined) out.push({ no: i + 1, text: op.was });
      return;
    }
    if (op.auto) {
      out.push({ no: i + 1, text });
      return;
    }
    const [s, e] = op.keep;
    const was = op.was ?? text.slice(0, s);
    const gone = op.was ? was.length - s - e : 0;
    const del = gone * BACKSPACE + (gone ? 0.2 : 0);
    const x = t - op.at;
    const typing = t < op.end + 0.05;
    let shown: string;
    if (x < del) {
      const left = Math.max(0, gone - Math.floor(x / BACKSPACE));
      shown = was.slice(0, s + left) + (op.was ? was.slice(was.length - e) : "");
    } else {
      const c = typedAfter(x - del, text.length - s - e);
      shown = text.slice(0, s + c) + (op.was ? text.slice(text.length - e) : "");
    }
    out.push({ no: i + 1, text: shown, caret: typing, fresh: op.at, changed: stage === "answer" });
  });
  return out;
};

const Editor: React.FC<{ t: number; stage: "first" | "answer"; k: number; fold?: number }> = ({ t, stage, k, fold = 0 }) => {
  const lines = editorLines(t, stage);
  return (
    <div
      style={{
        position: "absolute",
        left: EX,
        top: ETOP,
        width: EW,
        borderRadius: 26,
        background: PANE,
        border: `3px solid ${EDGE}`,
        overflow: "hidden",
        opacity: k,
        transform: `translateY(${(1 - k) * 30}px)`,
      }}
    >
      <div style={{ height: 50, display: "flex", alignItems: "center", gap: 14, paddingLeft: 24, background: "#15161C", borderBottom: `2px solid ${EDGE}` }}>
        {[0, 1, 2].map((i) => (
          <span key={i} style={{ width: 13, height: 13, borderRadius: 7, background: "#33353E" }} />
        ))}
        <span style={{ ...MONO, fontSize: 24, color: DIM, marginLeft: 14 }}>lru.js</span>
      </div>
      <div style={{ padding: "14px 0 18px" }}>
        {lines.map((l) => {
          // On the answer, lines 3 to 5 (the constructor's body and brace) fold away.
          const folding = stage === "answer" && l.no >= 3 && l.no <= 5;
          const h = folding ? LH * (1 - fold) : LH;
          const text = stage === "answer" && l.no === 2 && fold > 0.5 ? "  constructor(capacity) { … }" : l.text;
          return (
            <div
              key={l.no}
              style={{
                height: h,
                overflow: "hidden",
                display: "flex",
                alignItems: "center",
                background: l.caret ? "rgba(242,242,244,0.06)" : undefined,
                boxShadow: l.changed && l.fresh !== undefined && t >= l.fresh ? `inset 6px 0 0 ${INK}` : undefined,
                opacity: folding ? 1 - fold : 1,
              }}
            >
              <span style={{ ...MONO, fontSize: 24, color: "#4A4D57", width: 58, textAlign: "right", paddingRight: 18, flex: "0 0 58px" }}>{l.no}</span>
              <span style={{ ...MONO, fontSize: FS, whiteSpace: "pre" }}>
                <Code text={text} />
                {l.caret ? <span style={{ display: "inline-block", width: 3, height: FS * 1.1, background: INK, verticalAlign: "middle", marginLeft: 1, opacity: 0.9 }} /> : null}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const Editor1: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.editor1);
  if (k <= 0) return null;
  return <Editor t={t} stage="first" k={k} />;
};
const Editor2: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.editor2);
  if (k <= 0) return null;
  return <Editor t={t} stage="answer" k={k} fold={rise(t, B.fix + 0.1, 0.4)} />;
};

// The test runs -----------------------------------------------------------------------

type Step = { call: string; returned: number | null; order_oldest_first: number[]; evicted: number | null };
const FIRST_RUN = run.trace.first as Step[];
const ANSWER_RUN = run.trace.answer as Step[];
const CHIP_W = 268;
const chipX = (i: number) => 96 + (i % 3) * (CHIP_W + 42);
const chipY = (i: number) => 440 + Math.floor(i / 3) * 150;

const Chips: React.FC<{ t: number; steps: Step[]; at: number | null; shownAt: number[]; cold?: boolean }> = ({ t, steps, at, shownAt, cold }) => (
  <>
    {steps.map((s, i) => {
      const ran = cold || (at !== null && t >= at + i * STEP);
      const current = !cold && at !== null && t >= at + i * STEP && t < at + (i + 1) * STEP;
      const want = ANSWER_RUN[i].returned;
      const wrong = ran && s.returned !== null && s.returned !== want;
      const ok = ran && s.returned !== null && s.returned === want;
      const appear = cold ? 1 : rise(t, shownAt[i], 0.25);
      return (
        <div key={i} style={{ position: "absolute", left: chipX(i), top: chipY(i), width: CHIP_W, opacity: appear }}>
          <div
            style={{
              height: 76,
              borderRadius: 18,
              background: current ? "#22252E" : PANEL,
              border: `3px solid ${wrong ? ACCENT : current ? INK : EDGE}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              ...MONO,
              fontSize: 34,
              color: INK,
              transform: `scale(${1 + 0.06 * pulse(t, at === null ? -9 : at + i * STEP, 0.3)})`,
            }}
          >
            <span style={{ whiteSpace: "pre" }}>
              <Code text={s.call} />
            </span>
          </div>
          {s.returned !== null ? (
            <div style={{ height: 52, display: "flex", alignItems: "center", justifyContent: "center", gap: 12, ...MONO, opacity: ran ? 1 : 0 }}>
              <span style={{ fontSize: 40, fontWeight: 800, color: wrong ? ACCENT : INK }}>→ {s.returned}</span>
              {wrong ? <span style={{ fontSize: 24, color: DIM }}>want {want}</span> : null}
              {ok ? <span style={{ fontSize: 30, color: INK }}>✓</span> : null}
            </div>
          ) : null}
        </div>
      );
    })}
  </>
);

/** Shelf frames for a run starting at `at`. */
const runFrames = (steps: Step[], at: number, start: Frame[]): Frame[] => [
  ...start,
  ...steps.map((s, i) => {
    const m = s.call.match(/\((\d+)/);
    const key = m ? Number(m[1]) : null;
    const isGet = s.call.startsWith("get");
    return {
      t: at + i * STEP,
      order: s.order_oldest_first,
      lit: isGet && s.returned !== -1 ? key : null,
      hot: s.returned === -1 && s.returned !== ANSWER_RUN[i].returned ? null : null,
    };
  }),
];

const CAPACITY_Y = 770;
const SHELF_Y = 860;

const Test1: React.FC<{ t: number }> = ({ t }) => {
  const cold = t < SCENES.cold[1];
  const k = cold ? on(t, SCENES.cold) : on(t, SCENES.test1);
  if (k <= 0) return null;
  const shownAt = [B.p1, B.p2, B.g1, B.p3, B.gone8, B.gone8 + 0.15];
  let frames: Frame[];
  let ghost: { from: number; at: number } | null = null;
  if (cold) {
    frames = [{ t: 0, order: FIRST_RUN[5].order_oldest_first }];
  } else {
    // While she reads the calls: 1 and 2 go in, get(1) reads 1, and 3 waits. No answer yet.
    frames = runFrames(FIRST_RUN, RUN1, [
      { t: 0, order: [] },
      { t: B.p1, order: [1] },
      { t: B.p2, order: [1, 2] },
      { t: B.g1, order: [1, 2], lit: 1 },
      { t: B.p3, order: [1, 2], lit: null },
      { t: RUN1 - 0.35, order: [], clear: true },
    ]);
    // Stem 11, the why: back to after get(1), key 1 stays put, then 3 pushes it out.
    frames.push({ t: B.never11 - 0.3, order: FIRST_RUN[2].order_oldest_first, lit: 1 });
    frames.push({ t: B.came11 - 0.1, order: FIRST_RUN[3].order_oldest_first, lit: null });
    ghost = t >= B.never11 && t < B.came11 - 0.1 ? { from: 0, at: B.never11 } : null;
  }
  const replay = !cold && t >= B.never11 - 0.3;
  const waiting = !cold && t >= B.p3 && t < RUN1 - 0.35 ? rise(t, B.p3, 0.3) * (1 - rise(t, RUN1 - 0.6, 0.25)) : 0;
  return (
    <div style={{ opacity: k }}>
      <Chips t={t} steps={FIRST_RUN} at={cold ? null : RUN1} shownAt={shownAt} cold={cold} />
      <Label x={96} y={CAPACITY_Y} w={888} size={34} colour={INK} opacity={replay ? 0 : 1}>
        capacity 2
      </Label>
      {/* The result to check, at the biggest size: the cold open and the question about it. */}
      <div
        style={{
          position: "absolute",
          left: 96,
          width: 834,
          top: 1120,
          textAlign: "center",
          ...MONO,
          fontSize: 72,
          fontWeight: 800,
          color: ACCENT,
          opacity: cold ? 1 : rise(t, B.why10, 0.3) * (1 - rise(t, B.never11 - 0.5, 0.3)),
          whiteSpace: "nowrap",
        }}
      >
        get(1) → -1
      </div>
      {replay ? (
        <CallTag t={t} at={B.never11 - 0.3} y={CAPACITY_Y - 22} hot={t >= B.came11 - 0.1}>
          {t < B.setting11 ? "get(1)" : t < B.came11 - 0.1 ? <Code text="map.set(1, 1)" /> : "put(3, 3)"}
        </CallTag>
      ) : null}
      <Shelf t={t} y={SHELF_Y} slots={2} frames={frames} ghost={ghost} />
      {waiting > 0 ? (
        <div
          style={{
            position: "absolute",
            left: slotX(1, 2) + BOX / 2 + 24,
            top: SHELF_Y + 20,
            width: 150,
            height: 150,
            borderRadius: 20,
            border: `4px dashed ${INK}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            ...MONO,
            fontSize: 84,
            fontWeight: 800,
            color: INK,
            opacity: waiting,
            transform: `translateY(${-18 * Math.sin(t * 3)}px)`,
          }}
        >
          3
        </div>
      ) : null}
    </div>
  );
};

const Test2: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.test2);
  if (k <= 0) return null;
  const frames = runFrames(ANSWER_RUN, RUN2, [{ t: 0, order: [] }]);
  return (
    <div style={{ opacity: k }}>
      <Chips t={t} steps={ANSWER_RUN} at={RUN2} shownAt={ANSWER_RUN.map(() => RUN2 - 0.3)} />
      <Label x={96} y={CAPACITY_Y} w={888} size={34} colour={INK}>
        capacity 2
      </Label>
      <Shelf t={t} y={SHELF_Y} slots={2} frames={frames} />
    </div>
  );
};

// The cost chart ----------------------------------------------------------------------

const SIZES = [1_000, 10_000, 100_000, 1_000_000];
const SIZE_LABEL = ["1K", "10K", "100K", "1M"];
const CX = (i: number) => 200 + i * 220;
const CY = (ns: number) => 1120 - ((Math.log10(ns) - 1.5) / 3.7) * 600;

const Cost: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.cost);
  if (k <= 0) return null;
  const cost = run.cost as Record<string, Record<string, { ns_per_get: number }>>;
  const map = SIZES.map((s) => cost.map[String(s)].ns_per_get);
  const arr = SIZES.map((s) => cost.array[String(s)].ns_per_get);
  const mapK = interpolate(t, [S(15) + 0.3, B.million15 + 0.4], [0, 1], OUT);
  const arrK = interpolate(t, [B.array15, B.shift15 + 0.8], [0, 1], OUT);
  const path = (v: number[], kk: number) => {
    const pts = v.map((ns, i) => [CX(i), CY(ns)] as const);
    const total = 3 * kk;
    let d = `M ${pts[0][0]} ${pts[0][1]}`;
    for (let i = 1; i < pts.length; i++) {
      const f = Math.max(0, Math.min(1, total - (i - 1)));
      if (f <= 0) break;
      d += ` L ${lerp(pts[i - 1][0], pts[i][0], f)} ${lerp(pts[i - 1][1], pts[i][1], f)}`;
    }
    return d;
  };
  return (
    <div style={{ opacity: k }}>
      <Label x={96} y={450} w={834} size={30}>
        time for one get, our run
      </Label>
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        <line x1={150} y1={1140} x2={900} y2={1140} stroke={EDGE} strokeWidth={3} />
        <path d={path(arr, arrK)} stroke={ACCENT} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <path d={path(map, mapK)} stroke={INK} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        {map.map((ns, i) => (mapK * 3 >= i - 0.01 ? <circle key={`m${i}`} cx={CX(i)} cy={CY(ns)} r={11} fill={INK} /> : null))}
        {arr.map((ns, i) => (arrK > 0 && arrK * 3 >= i - 0.01 ? <circle key={`a${i}`} cx={CX(i)} cy={CY(ns)} r={11} fill={ACCENT} /> : null))}
      </svg>
      {SIZE_LABEL.map((s, i) => (
        <Label key={s} x={CX(i) - 70} w={140} y={1156} size={30}>
          {s}
        </Label>
      ))}
      <Label x={96} y={1204} w={834} size={26}>
        keys in the cache
      </Label>
      <div style={{ position: "absolute", left: 420, width: 480, top: CY(map[3]) - 100, textAlign: "right", opacity: rise(t, B.million15, 0.35) }}>
        <span style={{ ...MONO, fontSize: 30, color: DIM }}>Map </span>
        <span style={{ ...MONO, fontSize: 50, fontWeight: 800, color: INK }}>{n(map[3])} ns</span>
      </div>
      <div style={{ position: "absolute", left: 96, width: 760, top: CY(arr[3]) - 30, textAlign: "right", opacity: rise(t, B.shift15 + 0.6, 0.35) }}>
        <span style={{ ...MONO, fontSize: 30, color: DIM }}>array </span>
        <span style={{ ...MONO, fontSize: 50, fontWeight: 800, color: ACCENT }}>{n(arr[3])} ns</span>
      </div>
    </div>
  );
};

// The follow-up: hash map and doubly linked list ------------------------------------------

const NODES = [3, 1, 2];
const NODE_W = 180;
const NODE_H = 130;
const NY = 830;
const nodeX = (i: number) => 226 + i * 220;
const HEAD_X = 96;
const TAIL_X = 896;
const SENT_W = 80;
const MAP_Y = 590;

const ArrowSvg: React.FC<{ x1: number; y1: number; x2: number; y2: number; colour?: string; opacity?: number; dash?: boolean; curve?: number }> = ({
  x1,
  y1,
  x2,
  y2,
  colour = "#6A6D78",
  opacity = 1,
  dash,
  curve = 0,
}) => {
  const mx = (x1 + x2) / 2;
  const my = (y1 + y2) / 2 - curve;
  const a = curve ? Math.atan2(y2 - my, x2 - mx) : Math.atan2(y2 - y1, x2 - x1);
  const head = (d: number) => `${x2 - 18 * Math.cos(a + d)},${y2 - 18 * Math.sin(a + d)}`;
  return (
    <g opacity={opacity}>
      <path
        d={curve ? `M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}` : `M ${x1} ${y1} L ${x2} ${y2}`}
        stroke={colour}
        strokeWidth={4}
        fill="none"
        strokeDasharray={dash ? "10 10" : undefined}
        strokeLinecap="round"
      />
      <polygon points={`${x2},${y2} ${head(0.45)} ${head(-0.45)}`} fill={colour} />
    </g>
  );
};

/** Stem 16: a plain hash map puts keys where their hash says, so the order is gone. */
const SCATTER: Array<[number, number]> = [
  [760, 1000],
  [300, 900],
  [820, 640],
];
const Unordered: React.FC<{ t: number }> = ({ t }) => {
  const k = rise(t, S(16) - 0.1, 0.3) * (1 - rise(t, B.hashmap17 - 0.4, 0.3));
  if (k <= 0) return null;
  const go = rise(t, B.order16, 0.6);
  return (
    <div style={{ opacity: k }}>
      <Label x={slotX(0, 3) - 150} y={680 + BOX + 22} opacity={1 - go}>
        oldest
      </Label>
      <Label x={slotX(2, 3) - 150} y={680 + BOX + 22} opacity={1 - go}>
        newest
      </Label>
      {[2, 1, 3].map((key, i) => {
        const x = lerp(slotX(i, 3), SCATTER[i][0], go);
        const y = lerp(680, SCATTER[i][1], go) + 8 * Math.sin(t * 2 + i) * go;
        return (
          <div
            key={key}
            style={{
              position: "absolute",
              left: x - BOX / 2,
              top: y,
              width: BOX,
              height: BOX,
              borderRadius: 22,
              background: PANEL,
              border: "5px solid #3A3D47",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              ...MONO,
              fontSize: 112,
              fontWeight: 800,
              color: INK,
            }}
          >
            {key}
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 96, width: 888, top: 760, textAlign: "center", fontSize: 150, fontWeight: 800, color: DIM, opacity: rise(t, B.order16 + 0.5, 0.4) }}>?</div>
    </div>
  );
};

const List: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.list);
  if (k <= 0) return null;
  const mapIn = rise(t, B.hashmap17 - 0.2, 0.35);
  const nodesIn = (i: number) => pop(t, B.node17 - 0.1 + 0.15 * i, 0.4);
  const nextIn = rise(t, B.doubly17 - 0.1, 0.4);
  const prevIn = rise(t, B.doubly17 + 0.3, 0.4);
  const ends = rise(t, B.head17 - 0.1, 0.3);
  // Stem 18 to 19: the prev links, then a single link.
  const whyPrev = pulse(t, B.why18, 0.9);
  const singleFrom = B.one19;
  const prevGone = rise(t, singleFrom - 0.1, 0.3) * (1 - rise(t, B.evict20 - 0.3, 0.3));
  // Stem 19: node 1 lifts out of the middle; 3 is pointed past it.
  const lift = rise(t, B.middle19 - 0.1, 0.4) * (1 - rise(t, singleFrom - 0.2, 0.3));
  const bypass = rise(t, B.past19 - 0.2, 0.35) * (1 - rise(t, singleFrom - 0.2, 0.3));
  // The walk: a dot from head along next links to node 3, the one before 1.
  const walk = interpolate(t, [B.walk19, B.walk19 + 1.3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const walking = t >= B.walk19 && t < B.evict20 - 0.3;
  // Stems 20 and 21: the tail's node, its key, and the map entry it names.
  const evict = rise(t, B.evict20, 0.3);
  const ask = rise(t, B.delete20, 0.3);
  const keyLit = rise(t, B.stores21, 0.3);
  const removed = rise(t, B.remove21 - 0.1, 0.4);
  const nodeY = (i: number) => NY + (i === 1 ? 210 * lift : 0) + (i === 2 ? 190 * removed * removed : 0);
  const nodeOpacity = (i: number) => nodesIn(i) * (i === 2 ? 1 - removed : 1);
  const mid = NY + NODE_H / 2;
  const links: ReactNode[] = [];
  const xs = [HEAD_X + SENT_W, ...NODES.map((_, i) => nodeX(i)), TAIL_X];
  const xe = [HEAD_X + SENT_W, ...NODES.map((_, i) => nodeX(i) + NODE_W), TAIL_X];
  for (let i = 0; i < 4; i++) {
    const a = xe[i];
    const b = xs[i + 1];
    const skip = bypass > 0.5 && (i === 1 || i === 2);
    if (skip) continue;
    const hide = (i === 2 || i === 3) && removed > 0.5 ? 0 : 1;
    links.push(<ArrowSvg key={`n${i}`} x1={a + 6} y1={mid - 18} x2={b - 6} y2={mid - 18} opacity={nextIn * hide} colour="#8A8D98" />);
    links.push(
      <ArrowSvg key={`p${i}`} x1={b - 6} y1={mid + 18} x2={a + 6} y2={mid + 18} opacity={prevIn * hide * (1 - prevGone)} colour={whyPrev > 0.05 ? INK : "#6A6D78"} />,
    );
  }
  if (bypass > 0) {
    links.push(<ArrowSvg key="by" x1={xe[1] - 20} y1={NY + 4} x2={xs[3] + 20} y2={NY + 4} curve={150} opacity={bypass} colour={INK} />);
    links.push(<ArrowSvg key="byb" x1={xs[3] + 20} y1={NY + NODE_H - 4} x2={xe[1] - 20} y2={NY + NODE_H - 4} curve={-150} opacity={bypass} colour={INK} />);
  }
  // After the removal, node 1 is the oldest: it points at the tail.
  if (removed > 0.5) {
    links.push(<ArrowSvg key="nt" x1={xe[2] + 6} y1={mid - 18} x2={TAIL_X - 6} y2={mid - 18} opacity={rise(t, B.remove21 + 0.3, 0.3)} colour="#8A8D98" />);
    links.push(<ArrowSvg key="pt" x1={TAIL_X - 6} y1={mid + 18} x2={xe[2] + 6} y2={mid + 18} opacity={rise(t, B.remove21 + 0.3, 0.3)} colour="#6A6D78" />);
  }
  const dot = (() => {
    if (!walking) return null;
    const stops = [HEAD_X + SENT_W / 2, nodeX(0) + NODE_W / 2];
    const x = lerp(stops[0], stops[1], Math.min(1, walk * 1.4));
    return <circle cx={x} cy={NY - 34} r={18} fill={ACCENT} />;
  })();
  return (
    <div style={{ opacity: k }}>
      <Unordered t={t} />
      {/* The hash map: key to node. */}
      <div style={{ opacity: mapIn }}>
        <Label x={96} y={MAP_Y - 52} w={300} align="left" size={26}>
          hash map
        </Label>
        {NODES.map((key, i) => {
          const gone = i === 2 ? removed : 0;
          const asked = i === 2 ? ask * (1 - keyLit) : 0;
          return (
            <div
              key={key}
              style={{
                position: "absolute",
                left: nodeX(i) + NODE_W / 2 - 55,
                top: MAP_Y,
                width: 110,
                height: 96,
                borderRadius: 18,
                background: PANEL,
                border: `4px solid ${i === 2 && (ask > 0.5 || keyLit > 0.5) ? ACCENT : EDGE}`,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                ...MONO,
                fontSize: 48,
                fontWeight: 800,
                color: INK,
                opacity: 1 - gone,
                transform: `scale(${1 + 0.12 * Math.sin(Math.PI * Math.min(1, asked * 2)) * (asked > 0 && asked < 1 ? 1 : 0)})`,
              }}
            >
              {key}
              {asked > 0.5 ? <span style={{ position: "absolute", top: -48, fontSize: 40, color: ACCENT }}>?</span> : null}
            </div>
          );
        })}
      </div>
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        {NODES.map((_, i) => (
          <ArrowSvg
            key={`m${i}`}
            x1={nodeX(i) + NODE_W / 2}
            y1={MAP_Y + 102}
            x2={nodeX(i) + NODE_W / 2}
            y2={nodeY(i) - 10}
            opacity={rise(t, B.node17 + 0.1 + 0.15 * i, 0.3) * (i === 2 ? 1 - removed : 1)}
            dash
          />
        ))}
        {links}
        {dot}
        {/* The node's key names the map entry to delete. */}
        {keyLit > 0 && removed < 1 ? (
          <path
            d={`M ${nodeX(2) + 42} ${nodeY(2) + 8} C ${nodeX(2) + 10} ${MAP_Y + 220}, ${nodeX(2) + 30} ${MAP_Y + 150}, ${nodeX(2) + NODE_W / 2 - 30} ${MAP_Y + 100}`}
            stroke={ACCENT}
            strokeWidth={6}
            fill="none"
            opacity={keyLit * (1 - removed)}
          />
        ) : null}
      </svg>
      {/* head and tail */}
      {[
        [HEAD_X, "head"],
        [TAIL_X, "tail"],
      ].map(([x, name]) => (
        <div
          key={name as string}
          style={{
            position: "absolute",
            left: x as number,
            top: NY,
            width: SENT_W,
            height: NODE_H,
            borderRadius: 16,
            border: `3px dashed ${EDGE}`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            ...MONO,
            fontSize: 24,
            color: DIM,
            opacity: nodesIn(0),
          }}
        >
          {name}
        </div>
      ))}
      {NODES.map((key, i) => {
        const tail = i === 2 && evict > 0.5;
        return (
          <div
            key={key}
            style={{
              position: "absolute",
              left: nodeX(i),
              top: nodeY(i),
              width: NODE_W,
              height: NODE_H,
              borderRadius: 18,
              background: PANEL,
              border: `4px solid ${tail ? ACCENT : i === 1 && lift > 0.3 ? INK : "#3A3D47"}`,
              display: "flex",
              overflow: "hidden",
              opacity: nodeOpacity(i),
              transform: `scale(${0.6 + 0.4 * nodesIn(i)})`,
            }}
          >
            <div
              style={{
                flex: "0 0 50%",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                ...MONO,
                fontSize: 60,
                fontWeight: 800,
                color: i === 2 && keyLit > 0.5 ? "#0B0B0E" : INK,
                background: i === 2 && keyLit > 0.5 ? ACCENT : undefined,
                borderRight: `3px solid ${EDGE}`,
              }}
            >
              {key}
            </div>
            <div style={{ flex: 1, display: "flex", alignItems: "center", justifyContent: "center", ...MONO, fontSize: 46, color: DIM }}>{key}</div>
          </div>
        );
      })}
      {/* key and value, said once */}
      <Label x={nodeX(0) - 65} w={300} y={NY + NODE_H + 16} size={24} opacity={rise(t, B.node17 + 0.4, 0.3) * (1 - rise(t, B.why18, 0.3))}>
        key · value
      </Label>
      <Label x={HEAD_X - 20} w={300} y={NY + NODE_H + 16} size={26} align="left" colour={INK} opacity={ends * (1 - rise(t, B.why18, 0.3))}>
        newest
      </Label>
      <Label x={TAIL_X + SENT_W - 280} w={280} y={NY + NODE_H + 16} size={26} align="right" colour={INK} opacity={ends * (1 - rise(t, B.why18, 0.3))}>
        oldest
      </Label>
      {/* The single link: what it costs. */}
      <Label x={96} y={NY + NODE_H + 90} w={834} size={32} colour={ACCENT} opacity={rise(t, B.walk19, 0.3) * (1 - rise(t, B.evict20 - 0.3, 0.3))}>
        one link: walk from the head
      </Label>
    </div>
  );
};

// The verdict -------------------------------------------------------------------------

const Verdict: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.verdict);
  if (k <= 0) return null;
  const rows: Array<[string, number]> = [
    ["asked before coding", B.checked22],
    ["found why the test failed", B.reason22 - 0.3],
    ["get and put in O(1)", B.reason22 + 0.4],
  ];
  return (
    <div style={{ opacity: k }}>
      {rows.map(([text, at], i) => (
        <div key={text} style={{ position: "absolute", left: 150, width: 780, top: 900 + i * 80, display: "flex", gap: 24, alignItems: "center", opacity: rise(t, at, 0.35) }}>
          <span style={{ fontSize: 44, color: INK, transform: `scale(${pop(t, at, 0.4)})` }}>✓</span>
          <span style={{ fontSize: 42, fontWeight: 700, color: INK, letterSpacing: "-0.02em" }}>{text}</span>
        </div>
      ))}
      <div
        style={{
          position: "absolute",
          left: 96,
          width: 834,
          top: 1150,
          textAlign: "center",
          fontSize: 76,
          fontWeight: 800,
          letterSpacing: "-0.04em",
          color: INK,
          opacity: rise(t, B.round22 - 0.4, 0.3),
          transform: `scale(${0.7 + 0.3 * pop(t, B.round22 - 0.4, 0.45)})`,
        }}
      >
        Next round
      </div>
    </div>
  );
};

// The interviewer's needle --------------------------------------------------------------

const NEEDLE: Array<[number, number]> = [
  [0, 0.12],
  [B.rewind, 0.12],
  [B.start, 0.5],
  [B.good, 0.5],
  [B.good + 0.5, 0.64],
  [B.why10 - 0.1, 0.64],
  [B.why10 + 0.4, 0.32],
  [B.passes, 0.32],
  [B.passes + 0.5, 0.56],
  [B.array15, 0.56],
  [B.array15 + 0.5, 0.66],
  [B.doubly17, 0.66],
  [B.doubly17 + 0.5, 0.74],
  [B.constant19, 0.74],
  [B.constant19 + 0.5, 0.82],
  [B.remove21, 0.82],
  [B.remove21 + 0.5, 0.9],
  [B.round22 - 0.4, 0.9],
  [B.round22 + 0.3, 1],
];
/** When the needle starts each move, and which way, for its sound. The reset after the cold open is silent. */
export const NEEDLE_MOVES = NEEDLE.slice(1)
  .map((p, i) => ({ at: NEEDLE[i][0], up: p[1] > NEEDLE[i][1], moves: p[1] !== NEEDLE[i][1] }))
  .filter((m) => m.moves && m.at > B.start);
const needleAt = (t: number) => {
  let i = 0;
  while (i < NEEDLE.length - 1 && NEEDLE[i + 1][0] <= t) i++;
  if (i === NEEDLE.length - 1) return NEEDLE[i][1];
  const [a, va] = NEEDLE[i];
  const [b, vb] = NEEDLE[i + 1];
  // A small overshoot, like a meter.
  const k = interpolate(t, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.34, 1.5, 0.64, 1) });
  return va + (vb - va) * k;
};

const Gauge: React.FC<{ t: number; cx: number; cy: number; r: number; label: number }> = ({ t, cx, cy, r, label }) => {
  const v = Math.max(-0.03, Math.min(1.03, needleAt(t)));
  const a = Math.PI * (1 - v);
  const arc = (from: number, to: number) => {
    const p = (u: number) => [cx + r * Math.cos(Math.PI * (1 - u)), cy - r * Math.sin(Math.PI * (1 - u))];
    const [x1, y1] = p(from);
    const [x2, y2] = p(to);
    return `M ${x1} ${y1} A ${r} ${r} 0 0 1 ${x2} ${y2}`;
  };
  const hire = v >= 0.98;
  return (
    <>
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        <path d={arc(0, 1)} stroke="#2C2E36" strokeWidth={r * 0.16} fill="none" strokeLinecap="round" />
        <path d={arc(0, 0.3)} stroke={ACCENT} strokeOpacity={0.55} strokeWidth={r * 0.16} fill="none" strokeLinecap="round" />
        <path d={arc(0.7, 1)} stroke={INK} strokeOpacity={0.55} strokeWidth={r * 0.16} fill="none" strokeLinecap="round" />
        <line x1={cx} y1={cy} x2={cx + r * 0.86 * Math.cos(a)} y2={cy - r * 0.86 * Math.sin(a)} stroke={INK} strokeWidth={Math.max(4, r * 0.07)} strokeLinecap="round" />
        <circle cx={cx} cy={cy} r={r * 0.11} fill={INK} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: cx - 160,
          width: 320,
          top: cy + r * 0.18,
          textAlign: "center",
          ...MONO,
          fontSize: Math.min(54, Math.max(20, r * 0.32)) * label,
          fontWeight: hire ? 800 : 400,
          color: hire ? INK : DIM,
          whiteSpace: "nowrap",
        }}
      >
        {hire ? "hire" : "signal"}
      </div>
    </>
  );
};

// Your turn ---------------------------------------------------------------------------

const TURNS: Array<{ at: number; question: string; chips: string[]; right: number; reveal: number }> = [
  { at: FREEZES[0], question: "Which key should be gone?", chips: ["key 1", "key 2"], right: 1, reveal: B.two9 },
  { at: FREEZES[1], question: "No ordered map. What do you build?", chips: ["hash map + array", "hash map + linked list", "two hash maps"], right: 1, reveal: B.doubly17 },
  { at: FREEZES[2], question: "Which key do you delete from the map?", chips: ["search the whole map", "the key the node stores"], right: 1, reveal: B.stores21 },
];
export const TURN_TIMES = TURNS.map((x) => ({ at: x.at, reveal: x.reveal }));
export const FREEZE_LEN = 2.9;

const YourTurn: React.FC<{ t: number }> = ({ t }) => {
  const turn = TURNS.find((x) => t >= x.at - 0.05 && t < x.reveal + 1.4);
  if (!turn) return null;
  const k = rise(t, turn.at, 0.25) * (1 - rise(t, turn.reveal + 1.0, 0.35));
  const left = Math.max(0, FREEZE_LEN - 0.3 - (t - turn.at));
  const count = Math.ceil(left / ((FREEZE_LEN - 0.3) / 3));
  const ring = Math.max(0, Math.min(1, left / (FREEZE_LEN - 0.3)));
  const revealed = t >= turn.reveal;
  const R = 62;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: k }}>
      <div style={{ position: "absolute", left: 0, top: 410, width: 1080, height: 860, background: "rgba(7,7,11,0.94)" }} />
      <div style={{ position: "absolute", left: 96, width: 834, top: 450, display: "flex", alignItems: "center", gap: 28 }}>
        <svg width={2 * R + 12} height={2 * R + 12}>
          <circle cx={R + 6} cy={R + 6} r={R} stroke="#2C2E36" strokeWidth={10} fill="none" />
          <circle
            cx={R + 6}
            cy={R + 6}
            r={R}
            stroke={revealed ? INK : ACCENT}
            strokeWidth={10}
            fill="none"
            strokeDasharray={`${2 * Math.PI * R * (revealed ? 1 : ring)} ${2 * Math.PI * R}`}
            transform={`rotate(-90 ${R + 6} ${R + 6})`}
            strokeLinecap="round"
          />
          <text x={R + 6} y={R + 24} textAnchor="middle" fill={INK} style={{ ...MONO, fontSize: 54, fontWeight: 800 } as CSSProperties}>
            {revealed ? "✓" : count > 0 ? count : ""}
          </text>
        </svg>
        <div>
          <div style={{ ...MONO, fontSize: 28, color: ACCENT, fontWeight: 700, letterSpacing: "0.08em" }}>YOUR TURN</div>
          <div style={{ fontSize: 30, color: DIM, marginTop: 6 }}>answer before he does</div>
        </div>
      </div>
      <div style={{ position: "absolute", left: 96, width: 834, top: 630, fontSize: 56, fontWeight: 800, letterSpacing: "-0.035em", lineHeight: 1.1, color: INK }}>{turn.question}</div>
      {turn.chips.map((c, i) => {
        const right = i === turn.right;
        const r = revealed ? rise(t, turn.reveal, 0.3) : 0;
        return (
          <div
            key={c}
            style={{
              position: "absolute",
              left: 96,
              width: 760,
              top: 800 + i * 116,
              height: 92,
              borderRadius: 46,
              border: `4px solid ${right && r > 0.5 ? INK : "#3A3D47"}`,
              background: right && r > 0.5 ? INK : PANEL,
              color: right && r > 0.5 ? "#0B0B0E" : INK,
              display: "flex",
              alignItems: "center",
              paddingLeft: 36,
              gap: 22,
              fontSize: 40,
              fontWeight: 700,
              opacity: (revealed && !right ? 1 - 0.65 * r : 1) * rise(t, turn.at + 0.15 + 0.12 * i, 0.25),
              transform: `scale(${right ? 1 + 0.05 * pulse(t, turn.reveal, 0.4) : 1})`,
            }}
          >
            <span style={{ ...MONO, fontSize: 30, color: right && r > 0.5 ? "#0B0B0E" : DIM }}>{String.fromCharCode(65 + i)}</span>
            {c}
          </div>
        );
      })}
    </div>
  );
};

// Rewind ------------------------------------------------------------------------------

const Rewind: React.FC<{ t: number }> = ({ t }) => {
  if (t < B.rewind - 0.05 || t > B.start + 0.1) return null;
  const k = Math.sin(Math.PI * Math.max(0, Math.min(1, (t - B.rewind) / (REWIND + 0.1))));
  return (
    <div style={{ position: "absolute", left: 0, top: 410, width: 1080, height: 860, display: "flex", alignItems: "center", justifyContent: "center", opacity: k }}>
      <svg width={260} height={160} viewBox="0 0 260 160">
        <polygon points="130,20 130,140 20,80" fill={INK} />
        <polygon points="240,20 240,140 130,80" fill={INK} />
      </svg>
    </div>
  );
};

// Board and head ---------------------------------------------------------------------

export const Board: React.FC<{ t: number }> = ({ t }) => {
  // The board blurs a little while a "your turn" stop is up, and while it rewinds.
  const turn = TURNS.find((x) => t >= x.at - 0.05 && t < x.reveal + 1.4);
  const dim = turn ? rise(t, turn.at, 0.25) * (1 - rise(t, turn.reveal + 1.0, 0.35)) : 0;
  const rw = t >= B.rewind && t < B.start ? Math.sin((Math.PI * (t - B.rewind)) / REWIND) : 0;
  return (
    <>
      <div style={{ position: "absolute", inset: 0, filter: dim + rw > 0.01 ? `blur(${6 * Math.max(dim, rw)}px)` : undefined, transform: rw ? `translateX(${40 * rw}px)` : undefined }}>
        <Problem t={t} />
        <Rule t={t} />
        <MapIdea t={t} />
        <Editor1 t={t} />
        <Test1 t={t} />
        <Editor2 t={t} />
        <Test2 t={t} />
        <Cost t={t} />
        <List t={t} />
        <Verdict t={t} />
      </div>
      <Rewind t={t} />
      <YourTurn t={t} />
    </>
  );
};

/** The headline, the round's line and the interviewer's needle; the needle grows into the verdict. */
export const Head: React.FC<{ t: number }> = ({ t }) => {
  const big = rise(t, B.verdict - 0.2, 0.7);
  const cx = lerp(920, 540, big);
  const cy = lerp(306, 720, big);
  const r = lerp(56, 230, big);
  return (
    <>
      <div style={{ position: "absolute", top: 248, left: 96, width: 760, fontSize: 72, fontWeight: 800, letterSpacing: "-0.05em", lineHeight: 1, color: INK, whiteSpace: "nowrap" }}>
        Build an LRU cache
      </div>
      <div style={{ position: "absolute", top: 352, left: 96, ...MONO, fontSize: 26, color: DIM, whiteSpace: "nowrap" }}>coding round · get and put in O(1)</div>
      <Gauge t={t} cx={cx} cy={cy} r={r} label={1} />
    </>
  );
};

export { E };
