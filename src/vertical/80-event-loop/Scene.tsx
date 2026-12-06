import type { CSSProperties, ReactNode } from "react";
import { Easing, interpolate } from "remotion";
import run from "../../../curriculum/vertical/80-event-loop/runs/loop-01.json";
import { theme } from "../../shared/brand/theme";
import { ACCENT } from "../../shared/vertical/palette";
import { S, wordAt } from "./lines";
import paced from "./paced.json";

/**
 * The picture for VR80, the event loop interview. One machine runs through
 * it, the hero object: the snippet on top, then the microtask queue, the task
 * queue and the console. Each callback is a chip that drops into its queue
 * when its line runs and leaves for the console when the loop takes it, so the
 * viewer watches C pass B.
 *
 * Three rounds, each a prediction with a "your turn" stop:
 * 1. setTimeout against Promise.then: Egg says A D B C, Node prints A D C B.
 * 2. async/await: 1 4 2 3, which she gets right.
 * 3. a microtask that queues itself: the 0 ms timer waits for all ten million.
 *
 * Orange is what goes wrong: Egg's wrong guess, the timer kept waiting.
 * Every output and time is from `runs/loop-01.json`.
 *
 * Layout: mark 190, headline 248, round row 352, code 420, queues 830 and
 * 950, console 1070, captions on the baseline 1460.
 */

const P = paced as { end: number; freezes: Array<{ after: number; at: number }> };
export const END = P.end;
const W = (word: string, after: number) => wordAt(word, after);

export const B = {
  // Round 1
  eggA: S(2),
  eggD: W("d", S(2)),
  eggB: W("b", S(2)),
  eggC: W("c", S(2)),
  r1: S(3),
  a3: W("a", S(3)),
  d3: W("d", S(3)),
  c3: W("c", S(3)),
  b3: W("b", S(3)),
  task4: W("task", S(4)),
  micro4: W("microtask", S(4)),
  stack5: W("stack", S(5)),
  micro5: W("microtask", S(5)),
  task5: W("task", W("microtask", S(5)) + 0.1),
  jumps5: W("jumps", S(5)),
  zero6: S(6),
  sooner7: W("sooner", S(7)),
  millisecond7: W("millisecond", S(7)),
  // Round 2
  r2: S(8),
  one9: S(9),
  calling9: W("calling", S(9)),
  runs9: W("runs", S(9)),
  await9: W("await", S(9)),
  puts9: W("puts", S(9)),
  four9: W("four", S(9)),
  two9: W("two", S(9)),
  three9: W("three", S(9)),
  right10: W("right", S(10)),
  // Round 3
  last10: W("last", S(10)),
  keeps10: W("keeps", S(10)),
  r3: S(11),
  empty11: W("empty", S(11)),
  drains11: W("drains", S(11)),
  million11: W("million", S(11)),
  ms11: W("milliseconds", W("million", S(11))),
  repaint11: W("repaint", S(11)),
  verdict: S(12),
  queues12: W("queues", S(12)),
};
const FREEZES = P.freezes.map((f) => f.at);

const OUT = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) } as const;
const BACK = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.34, 1.45, 0.64, 1) } as const;
export const rise = (t: number, a: number, len = 0.3) => interpolate(t, [a, a + len], [0, 1], OUT);
const pop = (t: number, a: number, len = 0.35) => interpolate(t, [a, a + len], [0, 1], BACK);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const pulse = (t: number, a: number, len = 0.7) => (t < a || t > a + len ? 0 : Math.sin((Math.PI * (t - a)) / len));

export const INK = "#F2F2F4";
export const DIM = "#8B8B93";
const PANEL = "#15171D";
const EDGE = "#2A2C34";
const PANE = "#0E0F13";
export const MONO: CSSProperties = { fontFamily: theme.monoFamily, fontVariantLigatures: "none", fontFeatureSettings: '"liga" 0, "calt" 0' };
const n = (v: number) => v.toLocaleString("en-US");

const SYNTAX = { plain: "#D6D6DE", keyword: "#C792EA", type: "#5ED3C6", call: "#82AAFF", string: "#C3E88D", number: "#D7BAFF" };
const TOKEN = /("[^"]*")|\b(async|function|await|let|if|null)\b|\b(Promise|console)\b|\b([a-zA-Z_]\w*)(?=\()|(\b\d[\w]*)\b/g;
const KINDS = ["string", "keyword", "type", "call", "number"] as const;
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
  return <span style={{ whiteSpace: "pre" }}>{out}</span>;
};

const Label: React.FC<{ x: number; y: number; w?: number; children: ReactNode; colour?: string; size?: number; opacity?: number; align?: "left" | "center" | "right"; bold?: boolean }> = ({
  x,
  y,
  w = 300,
  children,
  colour = DIM,
  size = 26,
  opacity = 1,
  align = "center",
  bold,
}) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, textAlign: align, ...MONO, fontSize: size, fontWeight: bold ? 800 : 400, color: colour, opacity, whiteSpace: "nowrap" }}>
    {children}
  </div>
);

// The snippets -----------------------------------------------------------------------

const lines = (src: string) => src.trimEnd().split("\n");
const Q1 = lines(run.q1.source);
const Q2 = lines(run.q2.source);
const Q3 = lines(run.q3.source);
/** Which snippet is up, and which line is running: [from, line] pairs. */
const SNIPPETS: Array<{ from: number; to: number; code: string[]; title: string; run: Array<[number, number]> }> = [
  {
    from: -1,
    to: B.r2 - 0.3,
    code: Q1,
    title: "round 1",
    run: [
      [B.a3 - 0.45, 0],
      [B.a3 + 0.05, 1],
      [B.a3 + 0.3, 2],
      [B.d3 - 0.15, 3],
      [B.d3 + 0.3, -1],
      [B.c3 - 0.2, 2],
      [B.c3 + 0.3, -1],
      [B.b3 - 0.2, 1],
      [B.b3 + 0.3, -1],
    ],
  },
  {
    from: B.r2 - 0.3,
    to: B.last10,
    code: Q2,
    title: "round 2",
    run: [
      [B.one9 + 0.5, 5],
      [B.calling9, 6],
      [B.runs9, 1],
      [B.await9 - 0.1, 2],
      [B.four9 - 0.25, 7],
      [B.four9 + 0.4, -1],
      [B.two9 - 0.2, 3],
      [B.two9 + 0.3, -1],
      [B.three9 - 0.2, 5],
      [B.three9 + 0.4, -1],
    ],
  },
  {
    from: B.last10,
    to: B.verdict - 0.3,
    code: Q3,
    title: "round 3",
    run: [
      [B.last10 + 0.5, 0],
      [B.last10 + 0.9, 5],
      [B.last10 + 1.3, -1],
    ],
  },
];

const CODE_TOP = 420;
const LH = 40;
const Snippet: React.FC<{ t: number }> = ({ t }) => {
  const i = SNIPPETS.findIndex((s) => t >= s.from && t < s.to);
  if (i < 0) return null;
  const s = SNIPPETS[i];
  const k = (i === 0 ? 1 : rise(t, s.from, 0.35)) * (1 - rise(t, s.to - 0.3, 0.3));
  let running = -1;
  for (const [at, line] of s.run) if (t >= at) running = line;
  // The longest line fits the panel: 760 px of text at 0.6 em a character.
  const fs = Math.min(31, Math.floor(760 / (0.6 * Math.max(...s.code.map((l) => l.length)))));
  return (
    <div
      style={{
        position: "absolute",
        left: 96,
        top: CODE_TOP,
        width: 834,
        borderRadius: 24,
        background: PANE,
        border: `3px solid ${EDGE}`,
        overflow: "hidden",
        opacity: k,
        transform: `translateY(${(1 - k) * 24}px)`,
      }}
    >
      <div style={{ height: 46, display: "flex", alignItems: "center", gap: 12, paddingLeft: 22, background: "#15161C", borderBottom: `2px solid ${EDGE}` }}>
        {[0, 1, 2].map((d) => (
          <span key={d} style={{ width: 12, height: 12, borderRadius: 6, background: "#33353E" }} />
        ))}
        <span style={{ ...MONO, fontSize: 22, color: DIM, marginLeft: 12 }}>{`${s.title}.js`}</span>
      </div>
      <div style={{ padding: "12px 0 14px" }}>
        {s.code.map((line, j) => (
          <div key={j} style={{ height: LH, display: "flex", alignItems: "center", background: running === j ? "rgba(242,242,244,0.09)" : undefined, boxShadow: running === j ? `inset 6px 0 0 ${INK}` : undefined }}>
            <span style={{ ...MONO, fontSize: 22, color: "#4A4D57", width: 50, textAlign: "right", paddingRight: 16, flex: "0 0 50px" }}>{j + 1}</span>
            <span style={{ ...MONO, fontSize: fs }}>
              <Code text={line} />
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};

// The machine: two queues and the console --------------------------------------------

const LANE_X = 300;
const LANE_W = 630;
const MICRO_Y = 836;
const TASK_Y = 960;
const LANE_H = 104;
const CONSOLE_Y = 1086;
const CHIP_W = 170;

type Chip = { id: string; label: string; lane: "micro" | "task"; enter: number; leave: number; slot?: number; wide?: boolean };

/** Every callback: when it joins its queue and when the loop takes it. */
const CHIPS: Chip[] = [
  // Round 1, the real run.
  { id: "B1", label: "B", lane: "task", enter: B.a3 + 0.05, leave: B.b3 - 0.25 },
  { id: "C1", label: "C", lane: "micro", enter: B.a3 + 0.3, leave: B.c3 - 0.25 },
  // Round 1 again, while she explains it.
  { id: "B1r", label: "B", lane: "task", enter: S(4) + 0.2, leave: B.task5 - 0.1 },
  { id: "C1r", label: "C", lane: "micro", enter: S(4) + 0.35, leave: B.micro5 },
  // Round 2.
  { id: "T2", label: "3", lane: "task", enter: B.one9 + 0.5, leave: B.three9 - 0.25 },
  { id: "R2", label: "rest of load()", lane: "micro", enter: B.puts9, leave: B.two9 - 0.25, wide: true },
  // Round 3: the timer waits behind the microtask that keeps coming back.
  { id: "T3", label: "timer", lane: "task", enter: B.last10 + 0.5, leave: B.ms11 + 0.2, wide: true },
  { id: "A3", label: "again()", lane: "micro", enter: B.last10 + 0.9, leave: B.ms11 - 0.1, wide: true },
];

/** What the console shows, and from when: each line is [at, text, wrong?]. */
const PRINTS: Array<{ from: number; to: number; out: Array<[number, string]> }> = [
  {
    from: B.r1,
    to: S(4),
    out: [
      [B.a3, "A"],
      [B.d3, "D"],
      [B.c3, "C"],
      [B.b3, "B"],
    ],
  },
  {
    from: S(4),
    to: S(6) - 0.2,
    out: [
      [S(4), "A"],
      [S(4), "D"],
      [B.micro5 + 0.25, "C"],
      [B.task5 + 0.15, "B"],
    ],
  },
  {
    from: B.r2,
    to: B.last10,
    out: [
      [B.runs9, "1"],
      [B.four9, "4"],
      [B.two9, "2"],
      [B.three9, "3"],
    ],
  },
  { from: B.last10, to: B.verdict - 0.3, out: [[B.ms11 + 0.45, "timer"]] },
];

export const CHIP_TIMES = CHIPS.map((c) => c.enter);
export const PRINT_TIMES = [...new Set(PRINTS.flatMap((p) => p.out.map(([at]) => at)))].filter((a) => a > B.r1);
/** The returning microtask in round 3, a tick each time round, closer and closer. */
export const FLOOD_TICKS = (() => {
  const out: number[] = [];
  let at = B.r3 + 1.2;
  let gap = 0.32;
  while (at < B.ms11 - 0.15) {
    out.push(at);
    at += gap;
    gap = Math.max(0.07, gap * 0.86);
  }
  return out;
})();

const MACHINE: Array<readonly [number, number]> = [
  [-1, S(6) - 0.2],
  [B.r2, B.verdict - 0.3],
];
const machineOn = (t: number) => MACHINE.reduce((v, [a, b]) => Math.max(v, (a < 0 ? 1 : rise(t, a, 0.35)) * (1 - rise(t, b - 0.3, 0.3))), 0);

const Lane: React.FC<{ y: number; name: string; lit: number }> = ({ y, name, lit }) => (
  <>
    <Label x={96} y={y + LANE_H / 2 - 19} w={200} align="left" size={31} colour={lit > 0.05 ? INK : DIM} bold={lit > 0.5}>
      {name}
    </Label>
    <div
      style={{
        position: "absolute",
        left: LANE_X,
        top: y,
        width: LANE_W,
        height: LANE_H,
        borderRadius: 18,
        border: `3px solid ${lit > 0.05 ? `rgba(242,242,244,${0.3 + 0.6 * lit})` : "#363944"}`,
        background: "rgba(21,23,29,0.6)",
      }}
    />
  </>
);

const Machine: React.FC<{ t: number }> = ({ t }) => {
  const k = machineOn(t);
  if (k <= 0) return null;
  const microLit = Math.max(pulse(t, B.micro4, 1.2), pulse(t, B.micro5, 1.0), rise(t, B.r3 + 1.2, 0.3) * (1 - rise(t, B.ms11, 0.3)));
  const taskLit = Math.max(pulse(t, B.task4, 1.2), pulse(t, B.task5, 1.0));
  const prints = PRINTS.find((p) => t >= p.from && t < p.to);
  // Round 3: the microtask comes straight back, faster and faster.
  const flood = t >= B.r3 + 1.2 && t < B.ms11 - 0.1;
  const floodK = interpolate(t, [B.r3 + 1.2, B.ms11 - 0.1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const count = flood ? Math.round(Math.pow(10, 7 * floodK)) : t >= B.ms11 - 0.1 && t < B.verdict ? run.starve.microtasks : 0;
  return (
    <div style={{ opacity: k }}>
      <Lane y={MICRO_Y} name="microtasks" lit={microLit} />
      <Lane y={TASK_Y} name="tasks" lit={taskLit} />
      {CHIPS.map((c) => {
        if (t < c.enter - 0.05 || t > c.leave + 0.5) return null;
        const y = c.lane === "micro" ? MICRO_Y : TASK_Y;
        const w = c.wide ? 300 : CHIP_W;
        const inK = rise(t, c.enter, 0.4);
        const outK = rise(t, c.leave, 0.45);
        // In from the right end of the lane to the front; out to the console.
        const x = lerp(LANE_X + LANE_W - w - 14, LANE_X + 14, inK);
        const ox = lerp(x, 120, outK);
        const oy = lerp(y + 10, CONSOLE_Y + 60, outK);
        const spin = c.id === "A3" && flood ? (t * 7) % 1 : 0;
        return (
          <div
            key={c.id}
            style={{
              position: "absolute",
              left: ox,
              top: oy,
              width: w,
              height: LANE_H - 20,
              borderRadius: 16,
              background: "#22252E",
              border: `4px solid ${c.id === "T3" && t > B.r3 + 1.2 ? ACCENT : INK}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              ...MONO,
              fontSize: c.wide ? 34 : 54,
              fontWeight: 800,
              color: c.id === "T3" && t > B.r3 + 1.2 ? ACCENT : INK,
              opacity: Math.min(inK * 1.6, 1) * (1 - outK) * (spin ? 0.55 + 0.45 * Math.cos(spin * Math.PI * 2) : 1),
              transform: `scale(${spin ? 0.94 + 0.06 * Math.cos(spin * Math.PI * 2) : 1})`,
            }}
          >
            {c.label}
          </div>
        );
      })}
      {count > 0 ? (
        <div style={{ position: "absolute", left: LANE_X, top: MICRO_Y - 62, width: LANE_W, textAlign: "right", ...MONO, color: INK, whiteSpace: "nowrap" }}>
          <span style={{ fontSize: 44, fontWeight: 800 }}>{n(count)}</span>
          <span style={{ fontSize: 26, color: DIM }}> microtasks run</span>
        </div>
      ) : null}
      {/* The console. */}
      <div style={{ position: "absolute", left: 96, top: CONSOLE_Y, width: 834, height: 130, borderRadius: 20, background: PANE, border: `3px solid ${EDGE}` }} />
      <Label x={120} y={CONSOLE_Y + 12} w={200} align="left" size={22}>
        console
      </Label>
      <div style={{ position: "absolute", left: 120, top: CONSOLE_Y + 40, width: 780, display: "flex", gap: 34, alignItems: "center", ...MONO, fontSize: 64, fontWeight: 800, color: INK }}>
        {prints?.out
          .filter(([at]) => t >= at)
          .map(([at, text], i) => (
            <span key={i} style={{ transform: `scale(${0.6 + 0.4 * pop(t, at, 0.35)})`, display: "inline-block" }}>
              {text}
            </span>
          ))}
        {t >= B.right10 && t < B.last10 ? <span style={{ fontSize: 48, marginLeft: "auto", transform: `scale(${pop(t, B.right10, 0.4)})` }}>✓</span> : null}
      </div>
    </div>
  );
};

/** Round 1: what Egg said, under the real output, once the run has printed. */
const Guess: React.FC<{ t: number }> = ({ t }) => {
  const k = rise(t, B.b3 + 0.3, 0.35) * (1 - rise(t, S(6) - 0.5, 0.3));
  if (k <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 96, top: CONSOLE_Y + 148, width: 834, display: "flex", gap: 18, alignItems: "center", opacity: k, ...MONO, fontSize: 34, color: ACCENT }}>
      <span style={{ color: DIM }}>Egg said</span>
      <span style={{ fontWeight: 800, textDecoration: "line-through" }}>A D B C</span>
    </div>
  );
};

// 0 ms: what a zero timer really waits ------------------------------------------------

const Zero: React.FC<{ t: number }> = ({ t }) => {
  const k = rise(t, B.zero6 - 0.1, 0.35) * (1 - rise(t, B.r2 - 0.5, 0.3));
  if (k <= 0) return null;
  const med = run.zero.median_ms;
  // A ruler from 0 to 2 ms: where the timer was asked to run, and where it ran.
  const X0 = 150;
  const X1 = 870;
  const x = (ms: number) => lerp(X0, X1, ms / 2);
  const ran = rise(t, B.millisecond7 - 0.3, 0.6);
  return (
    <div style={{ opacity: k }}>
      <div style={{ position: "absolute", left: 96, width: 834, top: 820, textAlign: "center", ...MONO, fontSize: 56, fontWeight: 800, color: INK }}>
        <Code text="setTimeout(fn, 0)" />
      </div>
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        <line x1={X0} y1={1010} x2={X1} y2={1010} stroke={EDGE} strokeWidth={6} strokeLinecap="round" />
        {[0, 0.5, 1, 1.5, 2].map((ms) => (
          <line key={ms} x1={x(ms)} y1={996} x2={x(ms)} y2={1024} stroke="#4A4D57" strokeWidth={4} />
        ))}
        <line x1={x(0)} y1={1010} x2={x(med * ran)} y2={1010} stroke={INK} strokeWidth={10} strokeLinecap="round" opacity={ran > 0.01 ? 1 : 0} />
        <circle cx={x(0)} cy={1010} r={14} fill={DIM} />
        <circle cx={x(med * ran)} cy={1010} r={16} fill={INK} opacity={ran > 0.01 ? 1 : 0} />
      </svg>
      <Label x={x(0) - 100} w={200} y={1046} size={28} opacity={rise(t, B.zero6 + 0.3, 0.3)}>
        asked 0 ms
      </Label>
      <div style={{ position: "absolute", left: x(med) - 160, width: 320, top: 900, textAlign: "center", opacity: ran, ...MONO }}>
        <div style={{ fontSize: 60, fontWeight: 800, color: INK }}>{med.toFixed(1)} ms</div>
      </div>
      <Label x={x(med) - 200} w={400} y={1046} size={28} colour={INK} opacity={ran}>
        ran after
      </Label>
      <Label x={96} w={834} y={1110} size={26} opacity={rise(t, B.millisecond7 + 0.6, 0.4)}>
        {`median of ${n(run.zero.timers)} timers, Node`}
      </Label>
    </div>
  );
};

// Round 3's result ------------------------------------------------------------------

const Starved: React.FC<{ t: number }> = ({ t }) => {
  const k = rise(t, B.r3 + 1.2, 0.3) * (1 - rise(t, B.verdict - 0.3, 0.3));
  if (k <= 0) return null;
  const waited = interpolate(t, [B.r3 + 1.2, B.ms11], [0, run.starve.fastest_ms], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ opacity: k }}>
      <div style={{ position: "absolute", left: 96, top: CONSOLE_Y + 146, width: 834, display: "flex", gap: 18, alignItems: "center", ...MONO }}>
        <span style={{ fontSize: 30, color: DIM }}>timer waited</span>
        <span style={{ fontSize: 58, fontWeight: 800, color: ACCENT }}>{`${Math.round(waited)} ms`}</span>
        <span style={{ marginLeft: "auto", fontSize: 22, color: DIM, lineHeight: 1.3, textAlign: "right", opacity: rise(t, B.ms11 + 0.5, 0.4) }}>
          fastest of 11 runs
          <br />
          {`median ${Math.round(run.starve.median_wait_ms)} ms`}
        </span>
      </div>
    </div>
  );
};

// The verdict: the loop, as a list you keep --------------------------------------------

const Verdict: React.FC<{ t: number }> = ({ t }) => {
  const k = rise(t, B.verdict - 0.1, 0.35);
  if (k <= 0) return null;
  const steps: Array<[string, string]> = [
    ["1", "run the code on the stack"],
    ["2", "run every microtask"],
    ["3", "take one task"],
    ["", "back to 2"],
  ];
  return (
    <div style={{ opacity: k }}>
      <Label x={96} w={834} y={470} size={30}>
        the event loop
      </Label>
      {steps.map(([no, text], i) => (
        <div key={text} style={{ position: "absolute", left: 130, width: 800, top: 580 + i * 140, display: "flex", gap: 34, alignItems: "center", opacity: rise(t, B.verdict + 0.2 + 0.35 * i, 0.35) }}>
          <span
            style={{
              width: 86,
              height: 86,
              borderRadius: 43,
              border: no ? `4px solid ${INK}` : "none",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              ...MONO,
              fontSize: no ? 44 : 60,
              fontWeight: 800,
              color: INK,
            }}
          >
            {no || "↺"}
          </span>
          <span style={{ fontSize: 54, fontWeight: 800, letterSpacing: "-0.03em", color: i === 3 ? DIM : INK }}>{text}</span>
        </div>
      ))}
    </div>
  );
};

// Your turn ---------------------------------------------------------------------------

type Turn = { at: number; question: string; chips: string[]; right: number; egg: number; eggAt: number; reveal: number; away: number };
const TURNS: Turn[] = [
  { at: FREEZES[0], question: "What does it print?", chips: ["A B C D", "A D B C", "A D C B"], right: 2, egg: 1, eggAt: B.eggA, reveal: B.r1, away: B.r1 + 0.9 },
  { at: FREEZES[1], question: "What does it print?", chips: ["1 2 4 3", "1 4 2 3", "1 4 3 2"], right: 1, egg: 1, eggAt: B.one9, reveal: B.one9 + 0.2, away: B.one9 + 0.8 },
  { at: FREEZES[2], question: "When does the timer run?", chips: ["right away, it's 0 ms", "between two microtasks", "after the last microtask"], right: 2, egg: 2, eggAt: B.r3, reveal: B.r3 + 0.2, away: B.r3 + 1.1 },
];
export const TURN_TIMES = TURNS.map((x) => ({ at: x.at, reveal: x.reveal }));
export const FREEZE_LEN = 2.9;

const EggMark: React.FC = () => (
  <svg width={40} height={50} viewBox="0 0 112 140">
    <path d="M56 6 C88 6 106 52 106 84 C106 116 84 134 56 134 C28 134 6 116 6 84 C6 52 24 6 56 6 Z" fill="#F4EEE3" stroke="#3A3D47" strokeWidth={8} />
    <circle cx={38} cy={80} r={8} fill="#07070B" />
    <circle cx={74} cy={80} r={8} fill="#07070B" />
  </svg>
);

const turnUp = (t: number) => TURNS.find((x) => t >= x.at - 0.05 && t < x.away + 0.4);
const YourTurn: React.FC<{ t: number }> = ({ t }) => {
  const turn = turnUp(t);
  if (!turn) return null;
  const k = rise(t, turn.at, 0.25) * (1 - rise(t, turn.away, 0.35));
  const left = Math.max(0, FREEZE_LEN - 0.3 - (t - turn.at));
  const count = Math.ceil(left / ((FREEZE_LEN - 0.3) / 3));
  const ring = Math.max(0, Math.min(1, left / (FREEZE_LEN - 0.3)));
  const revealed = t >= turn.reveal;
  const R = 40;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: k }}>
      {/* Below the snippet, over the queues: the code stays readable while you answer. */}
      <div style={{ position: "absolute", left: 0, top: 822, width: 1080, height: 470, background: "rgba(7,7,11,0.96)" }} />
      <div style={{ position: "absolute", left: 96, width: 834, top: 842, display: "flex", alignItems: "center", gap: 24 }}>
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
          <text x={R + 6} y={R + 19} textAnchor="middle" fill={INK} style={{ ...MONO, fontSize: 40, fontWeight: 800 } as CSSProperties}>
            {revealed ? "✓" : count > 0 ? count : ""}
          </text>
        </svg>
        <div>
          <div style={{ ...MONO, fontSize: 24, color: ACCENT, fontWeight: 700, letterSpacing: "0.08em" }}>YOUR TURN · ANSWER BEFORE SHE DOES</div>
          <div style={{ fontSize: 46, fontWeight: 800, letterSpacing: "-0.03em", color: INK, marginTop: 4, whiteSpace: "nowrap" }}>{turn.question}</div>
        </div>
      </div>
      {turn.chips.map((c, i) => {
        const right = i === turn.right;
        const r = revealed ? rise(t, turn.reveal, 0.3) : 0;
        const egg = i === turn.egg && t >= turn.eggAt;
        return (
          <div
            key={c}
            style={{
              position: "absolute",
              left: 96,
              width: 740,
              top: 960 + i * 104,
              height: 86,
              borderRadius: 43,
              border: `4px solid ${right && r > 0.5 ? INK : egg && !right ? ACCENT : "#3A3D47"}`,
              background: right && r > 0.5 ? INK : PANEL,
              color: right && r > 0.5 ? "#0B0B0E" : INK,
              display: "flex",
              alignItems: "center",
              paddingLeft: 34,
              gap: 24,
              ...MONO,
              fontSize: 40,
              fontWeight: 800,
              opacity: (revealed && !right && !egg ? 1 - 0.65 * r : 1) * rise(t, turn.at + 0.15 + 0.12 * i, 0.25),
              transform: `scale(${right ? 1 + 0.05 * pulse(t, turn.reveal, 0.4) : 1})`,
            }}
          >
            <span style={{ fontSize: 28, color: right && r > 0.5 ? "#0B0B0E" : DIM }}>{String.fromCharCode(65 + i)}</span>
            <span style={{ whiteSpace: "pre" }}>{c}</span>
            {egg ? (
              <span style={{ marginLeft: "auto", marginRight: 26, transform: `scale(${pop(t, turn.eggAt, 0.4)})`, display: "flex" }}>
                <EggMark />
              </span>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

// Board and head ---------------------------------------------------------------------

export const Board: React.FC<{ t: number }> = ({ t }) => {
  const turn = turnUp(t);
  const dim = turn ? rise(t, turn.at, 0.25) * (1 - rise(t, turn.away, 0.35)) : 0;
  return (
    <>
      <Snippet t={t} />
      <div style={{ position: "absolute", inset: 0, filter: dim > 0.01 ? `blur(${6 * dim}px)` : undefined }}>
        <Machine t={t} />
        <Guess t={t} />
        <Zero t={t} />
        <Starved t={t} />
        <Verdict t={t} />
      </div>
      <YourTurn t={t} />
    </>
  );
};

const ROUNDS = [-1, B.r2 - 0.3, B.last10];
export const Head: React.FC<{ t: number }> = ({ t }) => {
  const round = ROUNDS.filter((a) => t >= a).length;
  return (
    <>
      <div style={{ position: "absolute", top: 248, left: 96, width: 888, fontSize: 76, fontWeight: 800, letterSpacing: "-0.05em", lineHeight: 1, color: INK, whiteSpace: "nowrap" }}>
        What does this print?
      </div>
      <div style={{ position: "absolute", top: 352, left: 96, display: "flex", gap: 12, alignItems: "center", ...MONO, fontSize: 26, color: DIM }}>
        <span>front-end round</span>
        <span style={{ marginLeft: 14 }}>question</span>
        {[1, 2, 3].map((i) => (
          <span
            key={i}
            style={{
              width: 16,
              height: 16,
              borderRadius: 8,
              background: i <= round ? INK : "#3A3B42",
              transform: `scale(${i === round && i > 1 ? 1 + 0.4 * (1 - rise(t, ROUNDS[i - 1], 0.4)) : 1})`,
            }}
          />
        ))}
      </div>
    </>
  );
};
