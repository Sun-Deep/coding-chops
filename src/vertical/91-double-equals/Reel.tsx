import type { CSSProperties, ReactNode } from "react";
import {
  Audio,
  interpolate,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
} from "remotion";
import words from "../../../curriculum/vertical/91-double-equals/audio/captions/edit.json";
import rows from "../../../curriculum/vertical/91-double-equals/audio/edit-map.json";
import run from "../../../curriculum/vertical/91-double-equals/runs/node-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { buildLines } from "../../shared/vertical/EggPotatoCaptions";
import { LEFT, RIGHT } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Watermark } from "../../shared/vertical/Watermark";
import { FPS } from "../../shared/video/timing";

/**
 * VR91, two equals signs gave away a keyboard. Moose and Bean in a shop's
 * back room (`scripts/blender/double-equals/film.py`, encoded to
 * public/vr91/film.mp4), under a code card.
 *
 * The card follows the talk: Bean's one-line check, what it compared when the
 * price came through empty, the checkable moment ("" == 0 is true, "" === 0
 * is false) at the largest size on screen, then the fix and the guard Moose
 * asks for. Every result is from `runs/node-01.json`.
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
export const DOUBLE_EQUALS_END = E(12) + 1.4;
export const DOUBLE_EQUALS_FRAMES = Math.floor(DOUBLE_EQUALS_END * FPS);

// The run: the card says only what Node said.
const empty = run.rows.find((r) => r.price === '""');
if (
  !empty ||
  empty.looseEqualsZero !== true ||
  empty.strictEqualsZero !== false ||
  empty.numberOf !== "0" ||
  run.checkout.withDoubleEquals !== "skipped payment" ||
  run.checkout.withTripleEquals !== "sent to payment"
)
  throw new Error("the run changed: check the script and the card");

const GROUND = "#0B0B0D";
const MONO: CSSProperties = {
  fontFamily: theme.monoFamily,
  fontVariantLigatures: "none",
  fontFeatureSettings: '"liga" 0, "calt" 0',
};
const SANS: CSSProperties = { fontFamily: theme.fontFamily };
const C = {
  plain: "#E4E4EA",
  kw: "#C792EA",
  fn: "#82AAFF",
  str: "#C3E88D",
  num: "#F78C6C",
  com: "#7E879A",
  lit: "#FFCB6B",
  dim: "#8A90A0",
};
const clampOpts = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;
const fade = (t: number, a: number, len = 0.25) =>
  interpolate(t, [a, a + len], [0, 1], clampOpts);
const ease = (t: number, a: number, b: number) => {
  const p = Math.max(0, Math.min(1, (t - a) / (b - a)));
  return p * p * (3 - 2 * p);
};

// Beats, from the take, the same as film.py ------------------------------------------------
const cut = (k: number) => S(k) - 0.12;
const B = {
  line: W("line", S(1)),
  keyboard: W("keyboard", S(2)),
  emptyText: W("empty", S(4)),
  zero4: W("zero", S(4)),
  numbers: W("numbers", S(6)),
  becomes: W("becomes", S(6)),
  yes: W("yes", S(6)),
  free7: W("free", S(7)),
  never: W("never", S(8)),
  no8: W("no", S(8) + 3),
  more: W("more", S(9)),
  stop: W("stop", S(10)),
  email: W("email", S(12)),
};
const PRINT_AT = B.keyboard - 0.9;

// The card ------------------------------------------------------------------------------------
type Tok = [string, keyof typeof C | "hot"];
type Line = { toks: Tok[]; size: number; from?: number; note?: Tok[] };
type Pane = {
  file: string;
  status: (t: number) => ReactNode;
  rows: Line[];
};

const Pill: React.FC<{ hot?: boolean; children: ReactNode }> = ({
  hot,
  children,
}) => (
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
    }}
  >
    <span
      style={{
        width: 10,
        height: 10,
        borderRadius: 5,
        background: hot ? ACCENT : "#A8AEBD",
      }}
    />
    {children}
  </div>
);

const checkRow = (op: Tok): Line => ({
  size: 42,
  toks: [
    ["if ", "kw"],
    ["(order.price ", "plain"],
    op,
    [" 0", "num"],
    [") {", "plain"],
  ],
});

const PANES: Array<[number, Pane]> = [
  [
    0,
    {
      file: "checkout.js",
      status: (t) =>
        t < PRINT_AT + 0.4 ? (
          <Pill>one-line speed-up</Pill>
        ) : (
          <Pill hot>payment skipped</Pill>
        ),
      rows: [
        { size: 34, toks: [["// free items skip the payment page", "com"]] },
        checkRow(["==", "hot"]),
        {
          size: 42,
          toks: [
            ["  skipPayment", "fn"],
            ["(order);", "plain"],
          ],
        },
        { size: 42, toks: [["}", "plain"]] },
      ],
    },
  ],
  [
    cut(4),
    {
      file: "what the check compared",
      status: () => <Pill hot>price service down</Pill>,
      rows: [
        {
          size: 46,
          toks: [["order.price", "plain"]],
          note: [
            ["  // ", "com"],
            ['""', "str"],
          ],
        },
        {
          size: 76,
          from: B.zero4 - 0.2,
          toks: [
            ['"" ', "str"],
            ["==", "hot"],
            [" 0", "num"],
          ],
          note: [["  ?", "dim"]],
        },
      ],
    },
  ],
  [
    cut(6),
    {
      file: "node",
      status: () => <Pill>two equals signs convert</Pill>,
      rows: [
        {
          size: 92,
          toks: [
            ['"" ', "str"],
            ["==", "hot"],
            [" 0", "num"],
          ],
        },
        {
          size: 40,
          from: B.numbers,
          toks: [
            ["Number", "fn"],
            ['("")', "str"],
          ],
          note: [["  // 0", "com"]],
        },
        { size: 92, from: B.yes - 0.1, toks: [["true", "hot"]] },
      ],
    },
  ],
  [
    cut(8),
    {
      file: "node",
      status: () => <Pill>three equals signs never convert</Pill>,
      rows: [
        {
          size: 92,
          toks: [
            ['"" ', "str"],
            ["===", "hot"],
            [" 0", "num"],
          ],
        },
        { size: 92, from: B.no8 - 0.1, toks: [["false", "hot"]] },
      ],
    },
  ],
  [
    cut(9),
    {
      file: "checkout.js",
      status: (t) =>
        t < B.email - 0.6 ? (
          <Pill>fixed</Pill>
        ) : (
          <Pill hot>keyboard: shipped</Pill>
        ),
      rows: [
        {
          size: 30,
          from: B.stop - 0.1,
          toks: [
            ["if ", "kw"],
            ["(order.price === ", "plain"],
            ['""', "str"],
            [") ", "plain"],
            ["stopOrder", "fn"],
            ["(order);", "plain"],
          ],
        },
        checkRow(["===", "hot"]),
        {
          size: 42,
          toks: [
            ["  skipPayment", "fn"],
            ["(order);", "plain"],
          ],
        },
        { size: 42, toks: [["}", "plain"]] },
      ],
    },
  ],
];

const paneAt = (t: number) => {
  let p = PANES[0][1];
  for (const [from, pane] of PANES) if (t >= from) p = pane;
  return p;
};
const rowHeight = (size: number) => Math.round(size * 1.36);
const CARD_TOP = 262;
const HEAD = 68;
const PAD = 20;
const shown = (pane: Pane, t: number) =>
  pane.rows.filter((r) => r.from === undefined || t >= r.from);
const cardHeight = (pane: Pane, t: number) =>
  HEAD + PAD * 2 + shown(pane, t).reduce((s, r) => s + rowHeight(r.size), 0);

const tokColor = (k: Tok[1]) => (k === "hot" ? ACCENT : C[k as keyof typeof C]);

const Card: React.FC<{ t: number; dy: number }> = ({ t, dy }) => {
  const pane = paneAt(t);
  // While Bean types the third "=", it arrives one character at a time.
  const typedThird = t >= cut(9) ? ease(t, B.more - 0.2, B.more + 0.1) : 1;
  return (
    <div
      style={{
        position: "absolute",
        left: LEFT,
        top: CARD_TOP + dy,
        width: RIGHT - LEFT,
        height: cardHeight(pane, t),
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
        <span style={{ ...MONO, fontSize: 24, color: C.dim }}>{pane.file}</span>
        {pane.status(t)}
      </div>
      <div style={{ padding: `${PAD}px 28px` }}>
        {shown(pane, t).map((row, i) => (
          <div
            key={i}
            style={{
              height: rowHeight(row.size),
              display: "flex",
              alignItems: "center",
              ...MONO,
              fontSize: row.size,
              fontWeight: row.size >= 70 ? 700 : 500,
              whiteSpace: "pre",
              opacity: row.from === undefined ? 1 : fade(t, row.from, 0.15),
            }}
          >
            {row.toks.map(([text, kind], j) => {
              const shownText =
                text === "===" && typedThird < 1
                  ? typedThird > 0.5
                    ? "==="
                    : "== "
                  : text;
              return (
                <span key={j} style={{ color: tokColor(kind) }}>
                  {shownText}
                </span>
              );
            })}
            {row.note?.map(([text, kind], j) => (
              <span
                key={`n${j}`}
                style={{
                  color: tokColor(kind),
                  fontSize: Math.min(row.size, 40),
                }}
              >
                {text}
              </span>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
};

// The opening: a headline over the card, then the card moves up -------------------------------
const OPEN_END = PRINT_AT;
const OPEN_DY = 206;
const OpeningHeadline: React.FC<{ t: number }> = ({ t }) => {
  const k = interpolate(
    t,
    [OPEN_END - 0.3, OPEN_END - 0.05],
    [1, 0],
    clampOpts,
  );
  if (k <= 0) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: LEFT,
        width: RIGHT - LEFT,
        top: 252,
        textAlign: "center",
        ...SANS,
        fontSize: 88,
        fontWeight: 800,
        letterSpacing: "-0.05em",
        lineHeight: 1.0,
        color: "#F2F2F4",
        opacity: k,
        whiteSpace: "nowrap",
      }}
    >
      <span style={{ color: ACCENT }}>Two equals signs</span>
      <br />
      gave away a keyboard
    </div>
  );
};

// Subtitles ---------------------------------------------------------------------------------
export const PHRASES: string[] = [
  "I made checkout faster.",
  "If something is free,\nit skips the payment page,",
  "and it only took one line.",
  "Then why did someone just buy\na mechanical keyboard",
  "and pay nothing?",
  "It can't be free.",
  "Oh no, the price service\nwent down a minute ago.",
  "So the price arrived\nas empty text,",
  "and your line asked whether\nempty text equals zero.",
  "Which is obviously no.",
  "With two equal signs,",
  "JavaScript turns both sides\ninto numbers first,",
  "and empty text becomes zero.",
  "So it said yes.",
  "So every order with a missing\nprice went out free?",
  "Every one.",
  "Three equal signs\nnever convert anything,",
  "so text is never\nequal to a number,",
  "and the check says no.",
  "Then I'll add one more\nequal sign, and we're safe.",
  "Safer, but a missing price\nshould stop the order,",
  "not decide it.",
  "Can we ask him to send\nthe keyboard back?",
  "You can write that email.",
];
const LINES = buildLines(PHRASES, Wd, E(12));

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

export const DoubleEqualsReel: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const dy = OPEN_DY * (1 - ease(t, OPEN_END - 0.2, OPEN_END + 0.2));
  const cardBottom = CARD_TOP + dy + cardHeight(paneAt(t), t);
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
        src={staticFile("vr91/film.mp4")}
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
          height: cardBottom + 110,
          background: `linear-gradient(${GROUND} 0px, ${GROUND} ${cardBottom - 10}px, ${GROUND}99 ${cardBottom + 40}px, ${GROUND}00 ${cardBottom + 110}px)`,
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
      <OpeningHeadline t={t} />
      <Subtitle frame={f} />
      <Watermark />
      <Audio src={staticFile("vr91/voice.mp3")} volume={1.1} />
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </div>
  );
};

// Sound: the things on screen ----------------------------------------------------------------
const at = (s: number) => Math.round(s * FPS);
type Cue = { at: number; name: string; gain?: number; playbackRate?: number };
const CUES: Cue[] = [
  // Bean's paw on the laptop, then the third "=".
  ...[0, 0.14, 0.3].map((d) => ({
    at: at(B.line - 0.35 + d),
    name: "kenney/click_004",
    gain: 0.35,
  })),
  ...[0, 0.16].map((d) => ({
    at: at(B.more - 0.2 + d),
    name: "kenney/click_004",
    gain: 0.4,
  })),
  // The receipt printer feeding paper, line by line.
  ...Array.from({ length: 9 }, (_, i) => ({
    at: at(PRINT_AT + 0.05 + i * 0.14),
    name: "kenney/tick_002",
    gain: 0.3,
    playbackRate: 1.4,
  })),
  { at: at(PRINT_AT + 1.35), name: "kenney/error_004", gain: 0.3 },
  // The checkable moments.
  { at: at(B.yes - 0.1), name: "kenney/error_004", gain: 0.35 },
  { at: at(B.no8 - 0.1), name: "kenney/confirmation_001", gain: 0.35 },
  // The keyboard box sliding off down the bench.
  { at: at(B.free7 - 0.9), name: "plate-swish", gain: 0.45, playbackRate: 0.8 },
  { at: at(B.free7 + 0.4), name: "kenney/impactWood_medium_001", gain: 0.3 },
];
