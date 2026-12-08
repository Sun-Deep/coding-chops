import type { CSSProperties, ReactNode } from "react";
import {
  Audio,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import words from "../../../curriculum/vertical/85-join-or/audio/captions/edit.json";
import rows from "../../../curriculum/vertical/85-join-or/audio/edit-map.json";
import run from "../../../curriculum/vertical/85-join-or/runs/join-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { buildLines } from "../../shared/vertical/EggPotatoCaptions";
import { LEFT, RIGHT } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Watermark } from "../../shared/vertical/Watermark";
import { FPS } from "../../shared/video/timing";

/**
 * VR85, a sales report with an OR in its JOIN. The split layout
 * (`Split.tsx` is the approved still): the query in a code card at the top for
 * the whole cut, Egg and Potato's counter below it from the Blender film
 * (`scripts/blender/join-or/film.py`, encoded to public/vr85/film.mp4), and
 * plain subtitles from the take.
 *
 * Every number is from `runs/join-01.json`. Timing is the take: `edit-map.json`
 * for the lines, `captions/edit.json` for the words, the same files the film
 * is animated from, so the card and the picture move together.
 */

type Row = { speaker: string; startS: number; endS: number };
type Word = { text: string; startMs: number; endMs: number };
const R = rows as Row[];
const Wd = words as Word[];
const S = (k: number) => R[k - 1].startS;
const E = (k: number) => R[k - 1].endS;
const bare = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
const W = (text: string, after = 0) => {
  const w = Wd.find(
    (x) => x.startMs / 1000 >= after - 0.05 && bare(x.text) === bare(text),
  );
  if (!w) throw new Error(`no word ${text} after ${after}`);
  return w.startMs / 1000;
};
export const REEL_END = E(14) + 1.4;
export const REEL_FRAMES = Math.round(REEL_END * FPS);

const GROUND = "#0B0B0D";
const MONO: CSSProperties = {
  fontFamily: theme.monoFamily,
  fontVariantLigatures: "none",
  fontFeatureSettings: '"liga" 0, "calt" 0',
};
const SANS: CSSProperties = { fontFamily: theme.fontFamily };
const C = { plain: "#D6D6DE", kw: "#C792EA", num: "#454B5A", dim: "#8A90A0" };
const CARD_TOP = 262;
const HEAD = 68;
const LINE = 58;
const PAD = 24;
const GUTTER = 64;
const fmt = (n: number) => n.toLocaleString("en-US");
const clampOpts = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;
const fade = (t: number, a: number, len = 0.25) =>
  interpolate(t, [a, a + len], [0, 1], clampOpts);

// The numbers ------------------------------------------------------------------------------
const SLOW_S = run.slow.explain_execution_ms / 1000;
const FAST_MS = run.fast.median_ms;
const PAIRS = run.slow.pairs_tested;

// Beats, from the take -----------------------------------------------------------------------
const B = {
  ids: W("customer", S(3)),
  email3: W("email", S(3)),
  indexed: W("indexed", S(4)),
  takes: W("takes", S(6)),
  fifty: S(7),
  ten: W("10", S(8)),
  split: W("split", S(10)),
  union: W("union", S(10)),
  done: S(11) - 0.05,
  builds: W("builds", S(12)),
  laptop: W("laptop", S(13)),
  twelve: W("12", S(14)),
};
// The query has been running this long at frame 0; it is cancelled when Potato says "Split it".
const RUN_AT_0 = Math.floor(SLOW_S - B.split - 8);
const TYPE = [B.split + 0.35, E(10) + 0.2] as const;

type Kind = "plain" | "kw" | "accent";
type Tok = [string, Kind];
const SLOW_ROWS: Tok[][] = [
  [
    ["SELECT", "kw"],
    [" c.name, o.total", "plain"],
  ],
  [
    ["FROM", "kw"],
    [" orders o", "plain"],
  ],
  [
    ["JOIN", "kw"],
    [" customers c", "plain"],
  ],
  [
    ["  ON", "kw"],
    [" o.customer_id = c.id", "plain"],
  ],
  [
    ["  OR", "accent"],
    [" o.email = c.email;", "plain"],
  ],
];
const FAST_ROWS: Tok[][] = [
  [
    ["SELECT", "kw"],
    [" c.name, o.total", "plain"],
  ],
  [
    ["FROM", "kw"],
    [" orders o ", "plain"],
    ["JOIN", "kw"],
    [" customers c", "plain"],
  ],
  [
    ["  ON", "kw"],
    [" o.customer_id = c.id", "plain"],
  ],
  [["UNION ALL", "accent"]],
  [
    ["SELECT", "kw"],
    [" c.name, o.total", "plain"],
  ],
  [
    ["FROM", "kw"],
    [" orders o ", "plain"],
    ["JOIN", "kw"],
    [" customers c", "plain"],
  ],
  [
    ["  ON", "kw"],
    [" o.email = c.email", "plain"],
  ],
  [
    ["WHERE", "kw"],
    [" o.customer_id ", "plain"],
    ["IS NULL", "kw"],
    [";", "plain"],
  ],
];
const rowText = (row: Tok[]) => row.map(([t]) => t).join("");
const FAST_CHARS = FAST_ROWS.reduce((n, r) => n + rowText(r).length, 0);

/** How many rows of the fix have started at time t. */
const typedRows = (t: number) => {
  let left = Math.round(
    interpolate(t, [TYPE[0], TYPE[1]], [0, FAST_CHARS], clampOpts),
  );
  let n = 0;
  for (const r of FAST_ROWS) {
    if (left <= 0) break;
    n += 1;
    left -= rowText(r).length;
  }
  return n;
};

/** Cut a row's tokens off after `chars` characters, for typing. */
const clip = (row: Tok[], chars: number): Tok[] => {
  const out: Tok[] = [];
  let left = chars;
  for (const [t, k] of row) {
    if (left <= 0) break;
    out.push([t.slice(0, left), k]);
    left -= t.length;
  }
  return out;
};

// The card ------------------------------------------------------------------------------------

const Pill: React.FC<{
  hot?: boolean;
  children: ReactNode;
  pulse?: number;
}> = ({ hot, children, pulse = 0 }) => (
  <div
    style={{
      display: "flex",
      alignItems: "center",
      gap: 10,
      borderRadius: 999,
      padding: "7px 16px",
      ...MONO,
      fontSize: 24,
      fontWeight: hot ? 700 : 500,
      color: hot ? ACCENT : "#A8AEBD",
      background: hot ? "#FF7A331F" : "#1A1F2B",
      transform: `scale(${1 + 0.06 * pulse})`,
      transformOrigin: "right center",
    }}
  >
    <span
      style={{
        width: 10,
        height: 10,
        borderRadius: 5,
        background: hot ? ACCENT : "#A8AEBD",
        opacity: hot ? 1 : 0.6 + 0.4 * pulse,
      }}
    />
    {children}
  </div>
);

const FOOTER = 34;
/** The fix is eight lines; they sit a little tighter so the scene keeps its room under the card. */
const lineH = (t: number) => (t >= TYPE[0] ? 50 : LINE);
const codeSize = (t: number) => (t >= TYPE[0] ? 35 : 38);
const cardHeight = (t: number, lines: number) =>
  HEAD + PAD * 2 + lineH(t) * lines + (t >= B.builds ? FOOTER : 0);

const clock = (s: number) =>
  `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

const Card: React.FC<{ t: number; dy?: number }> = ({ t, dy = 0 }) => {
  const typing = t >= TYPE[0];
  const typed = Math.round(
    interpolate(t, [TYPE[0], TYPE[1]], [0, FAST_CHARS], clampOpts),
  );
  let rows: Tok[][] = SLOW_ROWS;
  if (typing) {
    let left = typed;
    rows = FAST_ROWS.map((r) => {
      const c = clip(r, left);
      left -= rowText(r).length;
      return c;
    });
    // Only rows that have started, plus the one the caret is on.
    const started = Math.max(
      1,
      rows.findIndex((r) => r.length === 0) === -1
        ? rows.length
        : rows.findIndex((r) => r.length === 0),
    );
    rows = rows.slice(0, started);
  }
  const height = cardHeight(t, typing ? rows.length : SLOW_ROWS.length);

  // Which rows are lit.
  const hot: number[] = [];
  if (!typing) {
    if (t >= B.ids && t < B.takes) hot.push(3);
    if (t >= B.email3 && t < TYPE[0]) hot.push(4);
  } else if (t >= B.done && t < B.laptop) {
    hot.push(3);
  }

  let status: ReactNode;
  const pulse = 0.5 + 0.5 * Math.sin(t * 6);
  if (!typing && t < B.ten)
    status = <Pill pulse={pulse}>running {clock(RUN_AT_0 + t)}</Pill>;
  else if (!typing)
    status = (
      <Pill hot pulse={pulse}>
        {fmt(PAIRS)} pairs
      </Pill>
    );
  else if (t < B.done)
    status = (
      <Pill pulse={pulse}>{typed < FAST_CHARS ? "editing" : "running"}</Pill>
    );
  else status = <Pill hot>done in {FAST_MS.toFixed(1)} ms</Pill>;

  const caretOn = typing && t < B.done && Math.floor(t * 2.5) % 2 === 0;
  return (
    <div
      style={{
        position: "absolute",
        left: LEFT,
        top: CARD_TOP + dy,
        width: RIGHT - LEFT,
        height,
        borderRadius: 22,
        background: "#0F131B",
        border: "1px solid #232A38",
        boxShadow: "0 24px 60px #000000B0",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          height: HEAD,
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "0 22px 0 24px",
          borderBottom: "1px solid #1C2230",
        }}
      >
        <span style={{ ...MONO, fontSize: 26, color: C.dim }}>
          sales_report.sql
        </span>
        {status}
      </div>
      <div style={{ paddingTop: PAD }}>
        {rows.map((row, i) => (
          <div
            key={i}
            style={{
              position: "relative",
              height: lineH(t),
              display: "flex",
              alignItems: "center",
              ...MONO,
              fontSize: codeSize(t),
              whiteSpace: "pre",
              background: hot.includes(i) ? "#FF7A3317" : undefined,
            }}
          >
            {hot.includes(i) && (
              <span
                style={{
                  position: "absolute",
                  left: 0,
                  top: 0,
                  bottom: 0,
                  width: 5,
                  background: ACCENT,
                }}
              />
            )}
            <span
              style={{
                width: GUTTER,
                textAlign: "right",
                color: C.num,
                fontSize: 26,
              }}
            >
              {i + 1}
            </span>
            <span style={{ width: 26 }} />
            {row.map(([text, k], j) => (
              <span
                key={j}
                style={{
                  color: k === "accent" ? ACCENT : C[k],
                  fontWeight: k === "accent" ? 700 : 400,
                }}
              >
                {text}
              </span>
            ))}
            {caretOn && i === rows.length - 1 && (
              <span
                style={{
                  width: 4,
                  height: 44,
                  marginLeft: 2,
                  background: "#D6D6DE",
                }}
              />
            )}
          </div>
        ))}
      </div>
      {t >= B.builds && (
        <div
          style={{
            position: "absolute",
            left: 24,
            right: 24,
            bottom: 10,
            ...MONO,
            fontSize: 19,
            whiteSpace: "nowrap",
            color: "#6B7080",
            opacity: fade(t, B.builds),
          }}
        >
          Postgres {run.conditions.postgres.split(" ")[0]} ·{" "}
          {fmt(run.conditions.orders)} orders · {fmt(run.conditions.customers)}{" "}
          customers · email not indexed
        </div>
      )}
    </div>
  );
};

// Subtitles ---------------------------------------------------------------------------------------

export const PHRASES: string[] = [
  "Potato, the board meeting\nstarts in five minutes,",
  "and the sales report has been\nloading for almost six minutes!",
  "It's one JOIN, Egg.",
  "Two tables.",
  "Orders and customers!",
  "I match each order\non the customer ID,",
  "or on the email, for guest orders.",
  "Is the customer email indexed?",
  "Should it be?",
  "Then with that OR,\nPostgres can't look anything up.",
  "It takes every order and checks it\nagainst every customer.",
  "We have 50,000 customers!",
  "And 200,000 orders.",
  "That's 10 billion checks.",
  "For one report.",
  "Split it.",
  "Join on the ID,\njoin the guests on their email,",
  "and glue the two with UNION ALL.",
  "40 milliseconds?!",
  "Each half builds a lookup once,",
  "so every order goes straight\nto its customer.",
  "But it ran instantly on my laptop!",
  "Your laptop has 12 orders.",
];

const LINES = PHRASES.length ? buildLines(PHRASES, Wd, E(14)) : [];

const Subtitle: React.FC<{ frame: number }> = ({ frame }) => {
  const line = LINES.find((l) => frame >= l.from && frame < l.to);
  if (!line) return null;
  const k = interpolate(
    frame,
    [line.from, line.from + 4, line.to - 4, line.to],
    [0, 1, 1, 0],
    clampOpts,
  );
  return (
    <div
      style={{
        position: "absolute",
        left: 150,
        width: 780,
        bottom: 1920 - 1460,
        textAlign: "center",
        whiteSpace: "pre-line",
        opacity: k,
        ...SANS,
        fontSize: 46,
        fontWeight: 700,
        letterSpacing: "-0.015em",
        lineHeight: 1.24,
        color: "#F4F4F6",
        textShadow: "0 2px 12px #000000",
      }}
    >
      {line.text}
    </div>
  );
};

// The reel ------------------------------------------------------------------------------------------

/**
 * The opening headline, frame 0's topic (section 10 of the format standard).
 * The creator chose "top" on 8 Dec 2026: it sits above the card, which holds
 * 200 px lower for the first two seconds and slides up once the headline
 * has faded, by 2.5 s. "wall" (on the tiles under the card) and "none" stay for comparison.
 */
export type HeadlineMode = "none" | "top" | "wall";
const HEAD_OUT = [1.85, 2.1] as const;
/** The card waits for the headline to be gone, then slides up. */
const CARD_SLIDE = [2.1, 2.5] as const;
const SLOW_MIN = Math.floor(SLOW_S / 60);
const OpeningHeadline: React.FC<{ t: number; mode: HeadlineMode }> = ({
  t,
  mode,
}) => {
  if (mode === "none") return null;
  const k = interpolate(t, [HEAD_OUT[0], HEAD_OUT[1]], [1, 0], clampOpts);
  if (k <= 0) return null;
  const base: CSSProperties = {
    position: "absolute",
    left: LEFT,
    width: RIGHT - LEFT,
    textAlign: "center",
    ...SANS,
    fontWeight: 800,
    letterSpacing: "-0.05em",
    lineHeight: 1.0,
    color: "#F2F2F4",
    opacity: k,
  };
  const text = (
    <>
      This JOIN ran
      <br />
      for <span style={{ color: ACCENT }}>{SLOW_MIN} minutes.</span>
    </>
  );
  if (mode === "top")
    return <div style={{ ...base, top: 250, fontSize: 84 }}>{text}</div>;
  return (
    <div
      style={{
        ...base,
        top: 720,
        fontSize: 80,
        textShadow: "0 4px 24px #000000E6, 0 2px 6px #000000",
      }}
    >
      {text}
    </div>
  );
};

export const JoinOrReel: React.FC<{ headline?: HeadlineMode }> = ({
  headline = "top",
}) => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const dy =
    headline === "top"
      ? interpolate(t, [CARD_SLIDE[0], CARD_SLIDE[1]], [200, 0], {
          ...clampOpts,
          easing: (x: number) => x * x * (3 - 2 * x),
        })
      : 0;
  const cardBottom =
    CARD_TOP +
    dy +
    cardHeight(
      t,
      t >= TYPE[0]
        ? Math.max(1, Math.min(FAST_ROWS.length, typedRows(t)))
        : SLOW_ROWS.length,
    );
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: GROUND,
        overflow: "hidden",
      }}
    >
      <OffthreadVideo
        src={staticFile("vr85/film.mp4")}
        muted
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: 1080,
          height: 1920,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: 1080,
          height: cardBottom + 160,
          background: `linear-gradient(${GROUND} 0px, ${GROUND} ${cardBottom + 14}px, ${GROUND}99 ${cardBottom + 70}px, ${GROUND}00 ${cardBottom + 160}px)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 1240,
          width: 1080,
          height: 680,
          background: `linear-gradient(${GROUND}00 0px, ${GROUND}C7 220px, ${GROUND} 420px)`,
        }}
      />
      <Card t={t} dy={dy} />
      <OpeningHeadline t={t} mode={headline} />
      <Subtitle frame={f} />
      <Watermark />
      <Audio src={staticFile("vr85/voice.mp3")} volume={1.1} />
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </div>
  );
};

const at = (s: number) => Math.round(s * FPS);

/** The same search as film.py's search_phase: each ticket takes less time than the last. */
const SEARCH = [W("takes", S(6)) - 0.1, E(8) + 0.2] as const;
const ticketStarts = () => {
  const out: Array<[number, number]> = [];
  let t0 = SEARCH[0];
  let length = 1.6;
  while (t0 < SEARCH[1]) {
    out.push([t0, Math.min(length, SEARCH[1] - t0)]);
    t0 += length;
    length = Math.max(0.55, length * 0.78);
  }
  return out;
};
const BUILD = [W("builds", S(12)) - 0.1, W("every", S(12))] as const;

const CUES: Array<{
  at: number;
  name: string;
  gain?: number;
  playbackRate?: number;
}> = [
  // The wall clock, once a second, louder as the meeting gets closer.
  ...Array.from({ length: Math.floor(B.split) }, (_, i) => ({
    at: at(i + 0.02),
    name: "kenney/tick_001",
    gain: i > S(9) - 1 ? 0.5 : 0.16,
  })),
  { at: at(B.ids), name: "kenney/switch_003", gain: 0.45 },
  { at: at(B.email3), name: "kenney/switch_003", gain: 0.45 },
  // Every card she flips, and a new ticket propped on the box for every pass.
  ...ticketStarts().flatMap(([t0, len]) => [
    { at: at(t0), name: "kenney/impactWood_light_001", gain: 0.55 },
    ...Array.from({ length: 11 }, (_, k) => ({
      at: at(t0 + ((k + 0.5) * len) / 11),
      name: `kenney/click_00${2 + (k % 4)}`,
      gain: 0.32,
      playbackRate: 1.25,
    })),
  ]),
  { at: at(B.ten), name: "kenney/impactSoft_heavy_000", gain: 0.6 },
  // She types the fix.
  ...Array.from(
    { length: Math.floor(((TYPE[1] - TYPE[0]) * FPS) / 3) },
    (_, k) => ({
      at: at(TYPE[0]) + k * 3,
      name: `kenney/click_00${2 + ((k * 3) % 4)}`,
      gain: 0.26,
    }),
  ),
  { at: at(B.done), name: "kenney/confirmation_001", gain: 0.6 },
  // Cards into the carton, one pass.
  ...Array.from({ length: 9 }, (_, k) => ({
    at: at(BUILD[0] + ((k + 0.5) * (BUILD[1] - BUILD[0])) / 9),
    name: "kenney/impactGeneric_light_000",
    gain: 0.4,
    playbackRate: 1.1 + 0.03 * k,
  })),
  { at: at(W("straight", S(12))), name: "kenney/drop_002", gain: 0.55 },
  { at: at(S(14) + 0.9), name: "ceramic-clink", gain: 0.5 },
];
export const _beats = { B, TYPE, at };
