import type { CSSProperties, ReactNode } from "react";
import {
  Audio,
  interpolate,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
} from "remotion";
import words from "../../../curriculum/vertical/94-list-copy/audio/captions/edit.json";
import rows from "../../../curriculum/vertical/94-list-copy/audio/edit-map.json";
import run from "../../../curriculum/vertical/94-list-copy/runs/python-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { buildLines } from "../../shared/vertical/EggPotatoCaptions";
import { LEFT, RIGHT } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Watermark } from "../../shared/vertical/Watermark";
import { FPS } from "../../shared/video/timing";

/**
 * VR94, this is not a copy. Pip and Mochi in a pizzeria at night
 * (`scripts/blender/list-copy/film.py`, encoded to public/vr94/film.mp4),
 * under a code card.
 *
 * The card follows the talk: Pip types his kitchen code while he defends it,
 * then a Python prompt removes a pizza from `todo` and prints `orders` (the
 * checkable moment), then the one-word fix. What the prompt prints and the
 * counts in the pill are from `runs/python-01.json`.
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
export const LIST_COPY_END = 50.5;
export const LIST_COPY_FRAMES = Math.floor(LIST_COPY_END * FPS);

// The run: the card says only what Python said.
const LOST = run.todo_equals_orders.orders_left;
const KEPT = run.todo_equals_orders_copy.orders_left;
if (
  LOST !== 0 ||
  KEPT !== 12 ||
  run.repl.orders_after !== "['margherita', 'veggie']" ||
  run.repl.todo_is_orders !== "True"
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
  com: "#7E879A",
  dim: "#8A90A0",
};
const clampOpts = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;
const ease = (t: number, a: number, b: number) => {
  const p = Math.max(0, Math.min(1, (t - a) / (b - a)));
  return p * p * (3 - 2 * p);
};

// Beats, from the take, the same as film.py ------------------------------------------------
const cut = (k: number) => S(k) - 0.1;
const B = {
  crossed: W("crossed", S(2)),
  todo: W("todo", S(3)),
  clips: W("clips", S(5)),
  every: W("every", S(5)),
  came: W("came", S(5)),
  mine: W("mine", S(5)),
  back: W("back", S(6)),
  both: W("both", S(7)),
  dotcopy: W("orderscopy", S(9)),
  real: W("real", S(9)),
  leaves: W("leaves", S(9)),
  knock: W("knocking", S(11)),
};
const PRINT0 = B.dotcopy - 0.2;
const PRINT1 = B.dotcopy + 1.6;
const JUMP1 = B.real + 0.9;

// The picture moves with the film's own cuts so both ends stay clear: the list
// and the board drop below a tall card, and a talking close-up rises so the
// subtitles sit under the mouth.
const RAISE = -150;
const OFFSETS: Array<[number, number, number]> = [
  [S(2) - 0.1, B.todo - 0.25, RAISE],
  [B.todo - 0.25, S(4) - 0.1, 110],
  [S(4) - 0.1, B.clips + 0.2, RAISE],
  [B.clips + 0.2, B.every - 0.1, 130],
  [B.every - 0.1, S(6) - 0.1, 150],
  [S(6) - 0.1, B.back - 0.7, RAISE],
  [B.back - 0.7, S(7) + 0.9, 210],
  [S(7) + 0.9, S(8) - 0.1, RAISE],
  [S(9) - 0.1, PRINT0 - 0.3, RAISE],
  [S(10) - 0.1, S(11) - 0.1, RAISE],
];
const offsetAt = (t: number) =>
  OFFSETS.find(([a, b]) => t >= a && t < b)?.[2] ?? 0;

// The card ------------------------------------------------------------------------------------
type Kind = keyof typeof C;
type Tok = { text: string; kind: Kind; hot?: [number, number] };
/** `at` is when the line starts; with `cps` it is typed, without it appears. */
type Line = { toks: Tok[]; at: number; cps?: number; prompt?: boolean };
const ALWAYS = -1;
const END = 99;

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
      whiteSpace: "nowrap",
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

const tok = (kind: Kind, text: string, hot?: [number, number]): Tok => ({
  text,
  kind,
  hot,
});
const charsAt = (line: Line, t: number) =>
  line.cps === undefined
    ? t >= line.at
      ? Infinity
      : 0
    : Math.max(0, Math.floor((t - line.at) * line.cps));
const lengthOf = (line: Line) =>
  line.toks.reduce((n, x) => n + x.text.length, 0);

const HEAD = 68;
const PAD = 22;
const rowH = (size: number) => Math.round(size * 1.4);
const bodyHeight = (n: number, size: number) => HEAD + PAD * 2 + n * rowH(size);

const CodeLine: React.FC<{ t: number; line: Line; size: number }> = ({
  t,
  line,
  size,
}) => {
  let left = charsAt(line, t);
  const typing =
    line.cps !== undefined && t >= line.at && left < lengthOf(line);
  return (
    <div
      style={{
        height: rowH(size),
        display: "flex",
        alignItems: "center",
        ...MONO,
        fontSize: size,
        fontWeight: 500,
        whiteSpace: "pre",
      }}
    >
      {line.prompt && t >= line.at - 0.15 ? (
        <span style={{ color: C.dim }}>{">>> "}</span>
      ) : null}
      {line.toks.map((x, j) => {
        const text = x.text.slice(0, Math.max(0, left));
        left -= x.text.length;
        const hot = x.hot !== undefined && t >= x.hot[0] && t < x.hot[1];
        return (
          <span
            key={j}
            style={{
              color: hot ? ACCENT : C[x.kind],
              fontWeight: hot ? 700 : 500,
            }}
          >
            {text}
          </span>
        );
      })}
      {typing ? (
        <span
          style={{
            width: size * 0.5,
            height: size * 1.05,
            background: C.plain,
            opacity: 0.8,
          }}
        />
      ) : null}
    </div>
  );
};

// Pip's kitchen code. He types the function while he defends it.
const CODE = 38;
const TYPE0 = S(2) + 0.25;
const KITCHEN: Line[] = [
  {
    at: ALWAYS,
    toks: [
      tok("plain", "todo = orders", [B.todo - 0.1, END]),
      tok("com", "  # my own copy"),
    ],
  },
  {
    at: TYPE0,
    cps: 11,
    toks: [tok("kw", "def "), tok("fn", "bake"), tok("plain", "(pizza):")],
  },
  {
    at: TYPE0 + 1.6,
    cps: 14,
    toks: [
      tok("plain", "    oven."),
      tok("fn", "put"),
      tok("plain", "(pizza)"),
    ],
  },
  {
    at: B.crossed - 0.15,
    cps: 14,
    toks: [
      tok("plain", "    todo.remove(pizza)", [B.crossed - 0.2, B.todo - 0.1]),
    ],
  },
];
const FIXED: Line[] = KITCHEN.map((l) => ({
  at: ALWAYS,
  toks: l.toks.map((x) => ({ ...x, hot: undefined })),
}));

// The prompt: take a pizza off todo, then ask for orders.
const PROMPT = 36;
const PROMPT_ROWS = 6;
const IS0 = S(7) - 0.05;
const TRUE_AT = IS0 + 1.1;
const REPL: Line[] = [
  { at: ALWAYS, prompt: true, toks: [tok("plain", "orders")] },
  { at: ALWAYS, toks: [tok("str", run.repl.orders_before)] },
  {
    at: B.clips - 0.1,
    cps: 11,
    prompt: true,
    toks: [tok("plain", "todo = orders")],
  },
  {
    at: B.every - 0.1,
    cps: 13,
    prompt: true,
    toks: [
      tok("plain", "todo."),
      tok("fn", "remove"),
      tok("plain", "("),
      tok("str", '"pepperoni"'),
      tok("plain", ")"),
    ],
  },
  { at: B.came - 0.15, cps: 13, prompt: true, toks: [tok("plain", "orders")] },
  { at: B.mine, toks: [tok("str", run.repl.orders_after, [B.mine, IS0])] },
  {
    at: IS0,
    cps: 14,
    prompt: true,
    toks: [tok("plain", "todo "), tok("kw", "is"), tok("plain", " orders")],
  },
  {
    at: TRUE_AT,
    toks: [tok("kw", run.repl.todo_is_orders, [TRUE_AT, END])],
  },
];

type Pane = {
  file: string;
  status: (t: number) => ReactNode;
  height: (t: number) => number;
  body: (t: number) => ReactNode;
};
const Lines: React.FC<{ t: number; lines: Line[]; size: number }> = ({
  t,
  lines,
  size,
}) => (
  <div style={{ padding: `${PAD}px 28px` }}>
    {lines.map((line, i) => (
      <CodeLine key={i} t={t} line={line} size={size} />
    ))}
  </div>
);

const PANES: Array<[number, Pane]> = [
  [
    0,
    {
      file: "kitchen.py",
      status: () => <Pill hot>orders: {LOST} left</Pill>,
      height: (t) =>
        bodyHeight(
          1 +
            KITCHEN.slice(1).reduce(
              (n, l) => n + ease(t, l.at - 0.25, l.at),
              0,
            ),
          CODE,
        ),
      body: (t) => <Lines t={t} lines={KITCHEN} size={CODE} />,
    },
  ],
  [
    cut(5),
    {
      file: "python",
      status: (t) =>
        t >= TRUE_AT ? (
          <Pill hot>one list, two names</Pill>
        ) : t >= B.mine ? (
          <Pill hot>pepperoni is gone from orders</Pill>
        ) : (
          <Pill>take one pizza off todo</Pill>
        ),
      height: () => bodyHeight(PROMPT_ROWS, PROMPT),
      // The prompt scrolls by two rows when the last question goes in.
      body: (t) => {
        const up = 2 * rowH(PROMPT) * ease(t, IS0 - 0.25, IS0);
        return (
          <div
            style={{
              height: PROMPT_ROWS * rowH(PROMPT),
              margin: `${PAD}px 28px`,
              overflow: "hidden",
            }}
          >
            <div style={{ transform: `translateY(${-up}px)` }}>
              {REPL.map((line, i) => (
                <CodeLine key={i} t={t} line={line} size={PROMPT} />
              ))}
            </div>
          </div>
        );
      },
    },
  ],
  [
    cut(8),
    {
      file: "kitchen.py",
      status: (t) =>
        t < B.leaves ? (
          <Pill hot={t < B.dotcopy}>orders: {LOST} left</Pill>
        ) : (
          <Pill hot>orders: {KEPT} left</Pill>
        ),
      height: () => bodyHeight(4, CODE),
      body: (t) => {
        const typed = ".copy()".slice(
          0,
          Math.max(0, Math.floor((t - B.dotcopy - 0.35) * 8)),
        );
        const lines: Line[] = [
          {
            at: ALWAYS,
            toks: [
              tok("plain", "todo = orders"),
              tok("plain", typed, [0, END]),
              tok("com", "  # my own copy"),
            ],
          },
          ...FIXED.slice(1),
        ];
        return <Lines t={t} lines={lines} size={CODE} />;
      },
    },
  ],
];
const paneAt = (t: number) => {
  let pane = PANES[0][1];
  for (const [from, x] of PANES) if (t >= from) pane = x;
  return pane;
};
const CARD_TOP = 262;

const Card: React.FC<{ t: number; dy: number }> = ({ t, dy }) => {
  const pane = paneAt(t);
  return (
    <div
      style={{
        position: "absolute",
        left: LEFT,
        top: CARD_TOP + dy,
        width: RIGHT - LEFT,
        height: pane.height(t),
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
      {pane.body(t)}
    </div>
  );
};

// The opening: a headline over the card, then the card moves up -------------------------------
const OPEN_END = cut(2);
const OPEN_DY = 126;
const OpeningHeadline: React.FC<{ t: number }> = ({ t }) => {
  const o = interpolate(
    t,
    [OPEN_END - 0.3, OPEN_END - 0.05],
    [1, 0],
    clampOpts,
  );
  if (o <= 0) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: LEFT,
        width: RIGHT - LEFT,
        top: 258,
        textAlign: "center",
        ...SANS,
        fontSize: 96,
        fontWeight: 800,
        letterSpacing: "-0.05em",
        lineHeight: 1.0,
        color: "#F2F2F4",
        opacity: o,
        whiteSpace: "nowrap",
      }}
    >
      This is <span style={{ color: ACCENT }}>not a copy</span>
    </div>
  );
};

// Subtitles ---------------------------------------------------------------------------------
export const PHRASES: string[] = [
  "Pip, the riders leave\nin one minute",
  "with 12 pizzas,",
  "and the delivery board\njust went blank.",
  "Where are they going?",
  "That's not my fault,",
  "I never touched your list.",
  "I made my own copy",
  "and crossed off each pizza\nas it went in the oven.",
  "Your copy is one line, Pip.",
  "todo equals orders.",
  "Exactly, that's a copy.",
  "No, in Python that just clips",
  "a second name tag\nonto the same list,",
  "so every pizza\nyou crossed off yours",
  "came off mine.",
  "Fine, then I'll copy\nthe orders back",
  "from my list.",
  "Your list is my list, Pip,",
  "and they're both empty.",
  "But all the addresses\nwere on there!",
  "They were.",
  "Next time write",
  "orders.copy(),",
  "which makes a real",
  "second list,",
  "so crossing yours off\nleaves mine alone.",
  "And the 12 pizzas?",
  "Start knocking on doors",
  "and asking who ordered\npepperoni.",
];
const LINES = buildLines(PHRASES, Wd, E(11));

const Subtitle: React.FC<{ frame: number }> = ({ frame }) => {
  const line = LINES.find((l) => frame >= l.from && frame < l.to);
  if (!line) return null;
  const o = interpolate(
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
        opacity: o,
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

export const ListCopyReel: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const dy = OPEN_DY * (1 - ease(t, OPEN_END - 0.2, OPEN_END + 0.2));
  const cardBottom = CARD_TOP + dy + paneAt(t).height(t);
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
        src={staticFile("vr94/film.mp4")}
        muted
        style={{
          position: "absolute",
          left: 0,
          top: offsetAt(t),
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
          height: cardBottom + 70,
          background: `linear-gradient(${GROUND} 0px, ${GROUND} ${cardBottom - 10}px, ${GROUND}99 ${cardBottom + 24}px, ${GROUND}00 ${cardBottom + 70}px)`,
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
      <Audio src={staticFile("vr94/voice.mp3")} volume={1.4} />
      <Audio
        src={staticFile("vr94/score.mp3")}
        volume={(fr) => scoreLevel(fr / FPS)}
      />
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </div>
  );
};

// Sound: the things on screen ----------------------------------------------------------------
// The score stays 8 to 13 dB under the voices, a little lower while Mochi
// explains, and comes up for the closing button once the last word is out.
const scoreLevel = (t: number) =>
  interpolate(
    t,
    [0, 0.3, S(5) - 0.3, S(5), E(7), E(7) + 0.3, E(11) - 0.02, E(11) + 0.08],
    [0.28, 0.24, 0.24, 0.18, 0.18, 0.21, 0.21, 0.5],
    clampOpts,
  );
const at = (s: number) => Math.round(s * FPS);
type Cue = {
  at: number;
  name: string;
  gain?: number;
  playbackRate?: number;
  durationInFrames?: number;
};
/** One key for every second character typed. */
const keys = (from: number, chars: number, cps: number): Cue[] =>
  Array.from({ length: Math.ceil(chars / 2) }, (_, i) => ({
    at: at(from + (i * 2) / cps),
    name: `kenney/click_00${2 + (i % 2)}`,
    gain: 0.2,
    playbackRate: 1 + 0.08 * ((i * 7) % 4),
  }));
const CUES: Cue[] = [
  // The board's last line goes out.
  { at: at(0.85), name: "kenney/switch_003", gain: 0.45 },
  // The clock on the wall, once a second while the riders are waiting.
  ...Array.from({ length: 6 }, (_, i) => ({
    at: at(i + 1),
    name: "kenney/tick_001",
    gain: 0.3,
  })),
  // Every line typed on the card.
  ...[...KITCHEN, ...REPL].flatMap((l) =>
    l.cps === undefined ? [] : keys(l.at, lengthOf(l), l.cps),
  ),
  ...keys(B.dotcopy + 0.35, 7, 8),
  // Python answers: pepperoni is gone, and the two names are one list.
  { at: at(B.mine), name: "kenney/error_004", gain: 0.3 },
  { at: at(TRUE_AT), name: "kenney/click_004", gain: 0.4 },
  // Pip lifts his tag off the paper, and it falls back.
  { at: at(B.back - 0.5), name: "plate-swish", gain: 0.3, playbackRate: 1.6 },
  { at: at(B.both + 0.1), name: "kenney/impactGeneric_light_000", gain: 0.3 },
  // Rain on the street, for as long as the window fills the frame.
  {
    at: at(S(8) - 0.1),
    name: "rain-bed",
    gain: 0.25,
    durationInFrames: at(S(9) - S(8)),
  },
  // The printer feeds out the second list, and the todo tag clips onto it.
  ...Array.from({ length: Math.floor((PRINT1 - PRINT0) / 0.1) }, (_, i) => ({
    at: at(PRINT0 + i * 0.1),
    name: "kenney/tick_002",
    gain: 0.22,
    playbackRate: 0.9 + 0.1 * (i % 2),
  })),
  { at: at(B.real - 0.1), name: "plate-swish", gain: 0.3, playbackRate: 1.5 },
  { at: at(JUMP1), name: "kenney/click_005", gain: 0.5 },
  { at: at(B.leaves), name: "kenney/confirmation_001", gain: 0.35 },
  // Knocking on doors.
  ...[0, 0.18, 0.36].map((d) => ({
    at: at(E(11) + 0.65 + d),
    name: "kenney/impactWood_medium_001",
    gain: 0.5,
  })),
];
