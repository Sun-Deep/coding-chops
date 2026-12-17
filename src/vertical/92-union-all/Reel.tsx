import type { CSSProperties, ReactNode } from "react";
import {
  Audio,
  interpolate,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
} from "remotion";
import words from "../../../curriculum/vertical/92-union-all/audio/captions/edit.json";
import rows from "../../../curriculum/vertical/92-union-all/audio/edit-map.json";
import run from "../../../curriculum/vertical/92-union-all/runs/union-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { buildLines } from "../../shared/vertical/EggPotatoCaptions";
import { LEFT, RIGHT } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Watermark } from "../../shared/vertical/Watermark";
import { FPS } from "../../shared/video/timing";

/**
 * VR92, UNION threw away two ice creams. Pip and Mochi on a boardwalk at
 * sunset (`scripts/blender/union-all/film.py`, encoded to public/vr92/film.mp4),
 * under a code card.
 *
 * The card follows the talk: Pip's report query with its result against the
 * jar, then both carts side by side, where the two copies light up and the
 * second of each is struck out (the checkable moment, the largest thing on
 * screen), then the fix, then the coupon list where UNION is the right call.
 * Every row and total is from `runs/union-01.json`.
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
export const UNION_ALL_END = 77.0;
export const UNION_ALL_FRAMES = Math.floor(UNION_ALL_END * FPS);

// The run: the card says only what Postgres said.
type Sale = [string, number];
const PIP = run.pip as Sale[];
const MOCHI = run.mochi as Sale[];
if (
  run.union.rows !== 8 ||
  run.union.dollars !== 27 ||
  run.union_all.rows !== 10 ||
  run.union_all.dollars !== 33 ||
  run.coupons.union !== 4 ||
  run.coupons.union_all !== 6 ||
  PIP[0][0] !== "vanilla" ||
  MOCHI[0][0] !== "vanilla" ||
  PIP[1][0] !== "chocolate" ||
  MOCHI[2][0] !== "chocolate"
)
  throw new Error("the run changed: check the script and the card");
const GONE = run.union_all.dollars - run.union.dollars;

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
  jar: W("jar", S(1)),
  eight: W("eight", S(1)),
  swoop: W("swooped", S(2)),
  gull: W("seagull", S(2)),
  stop: W("stop", S(3)),
  flavor4: W("flavor", S(4)),
  carts4: W("carts", S(4)),
  stacks: W("stacks", S(4)),
  union4: W("union", S(4)),
  vanilla: W("vanilla", S(6)),
  choc: W("chocolate", S(7)),
  twins: W("twins", S(7)),
  gone: W("gone", S(7)),
  all: W("all", S(9)),
  sales: W("sales", S(10)),
  regular: W("regular", S(11)),
  two11: W("two", S(11)),
};
const WALK0 = B.stop + 0.9;
const WALK1 = WALK0 + 1.4;
const STACK0 = B.stacks - 0.1;
const BLOW0 = B.twins + 0.9;
const RUN0 = BLOW0 + 0.3;
const RUN1 = BLOW0 + 1.7;
const BACKWALK0 = S(9) + 0.8;
const BACKWALK1 = S(9) + 4.4;
const RETURN0 = B.all + 0.1;
const JUMP = S(10) + 0.05;
const LEAVE0 = B.regular - 0.6;
const LEAVE1 = LEAVE0 + 2.2;

// The card ------------------------------------------------------------------------------------
type Kind = keyof typeof C | "hot";
type Tok = { text: string; kind: Kind; hotFrom?: number; from?: number };
type Pane = {
  file: string;
  status: (t: number) => ReactNode;
  height: (t: number) => number;
  body: (t: number) => ReactNode;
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

const k = (text: string, extra: Partial<Tok> = {}): Tok => ({
  text,
  kind: "kw",
  ...extra,
});
const p = (text: string, extra: Partial<Tok> = {}): Tok => ({
  text,
  kind: "plain",
  ...extra,
});

const CODE = 38;
const rowH = (size: number) => Math.round(size * 1.4);
const HEAD = 68;
const PAD = 22;

const CodeLines: React.FC<{ t: number; lines: Tok[][]; size?: number }> = ({
  t,
  lines,
  size = CODE,
}) => (
  <div style={{ padding: `${PAD}px 28px` }}>
    {lines.map((line, i) => (
      <div
        key={i}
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
        {line.map((tok, j) => {
          const hot =
            tok.kind === "hot" ||
            (tok.hotFrom !== undefined && t >= tok.hotFrom);
          return (
            <span
              key={j}
              style={{
                color: hot ? ACCENT : C[tok.kind as keyof typeof C],
                fontWeight: hot ? 700 : 500,
                opacity: tok.from === undefined ? 1 : fade(t, tok.from, 0.12),
              }}
            >
              {tok.text}
            </span>
          );
        })}
      </div>
    ))}
  </div>
);
const codeHeight = (n: number, size = CODE) => HEAD + PAD * 2 + n * rowH(size);

// Pip's report, as he reads it out: the columns, the carts, then UNION.
const report = (
  all: boolean,
  readAt?: { cols: number; carts: number; union: number },
): Tok[][] => [
  [
    k("SELECT "),
    p("flavor, price", readAt ? { hotFrom: readAt.cols, kind: "plain" } : {}),
    k(" FROM "),
    p("pip_cart", readAt ? { hotFrom: readAt.carts } : {}),
  ],
  all
    ? [
        k("UNION", { kind: "hot" }),
        k(" ALL", { kind: "hot", from: B.all - 0.1 }),
      ]
    : [k("UNION", readAt ? { hotFrom: readAt.union } : { kind: "hot" })],
  [
    k("SELECT "),
    p("flavor, price"),
    k(" FROM "),
    p("mochi_cart", readAt ? { hotFrom: readAt.carts } : {}),
    p(";"),
  ],
];

// Both carts side by side, the copies lit, then struck.
const TABLE = 44;
const TABLE_ROW = Math.round(TABLE * 1.32);
const copyOf = (cart: "pip" | "mochi", i: number) => {
  const flavor = (cart === "pip" ? PIP : MOCHI)[i][0];
  if (flavor === "vanilla")
    return { lit: B.vanilla - 0.1, struck: cart === "mochi" };
  if (flavor === "chocolate")
    return { lit: B.choc - 0.1, struck: cart === "mochi" };
  return null;
};
const Carts: React.FC<{ t: number }> = ({ t }) => (
  <div
    style={{
      padding: `${PAD - 6}px 28px ${PAD}px`,
      display: "flex",
      gap: 36,
    }}
  >
    {(["pip", "mochi"] as const).map((cart) => (
      <div key={cart} style={{ flex: 1 }}>
        <div
          style={{
            ...MONO,
            fontSize: 24,
            color: C.dim,
            height: 40,
            display: "flex",
            alignItems: "center",
          }}
        >
          {cart}_cart
        </div>
        {(cart === "pip" ? PIP : MOCHI).map(([flavor, price], i) => {
          const copy = copyOf(cart, i);
          const lit = copy ? ease(t, copy.lit, copy.lit + 0.2) : 0;
          const struck = copy?.struck ? ease(t, BLOW0 - 0.1, BLOW0 + 0.2) : 0;
          const back = copy?.struck ? ease(t, RETURN0, RETURN0 + 0.3) : 0;
          const s = struck * (1 - back);
          return (
            <div
              key={flavor}
              style={{
                position: "relative",
                height: TABLE_ROW,
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                ...MONO,
                fontSize: TABLE,
                fontWeight: lit > 0.5 ? 700 : 500,
                opacity: 1 - 0.6 * s,
              }}
            >
              <span style={{ color: lit > 0.5 ? ACCENT : C.str }}>
                {flavor}
              </span>
              <span style={{ color: lit > 0.5 ? ACCENT : C.num }}>{price}</span>
              <div
                style={{
                  position: "absolute",
                  left: 0,
                  top: TABLE_ROW / 2 - 2,
                  height: 4,
                  width: `${100 * s}%`,
                  background: ACCENT,
                  borderRadius: 2,
                }}
              />
            </div>
          );
        })}
      </div>
    ))}
  </div>
);
const cartsHeight = HEAD + PAD * 2 - 6 + 40 + 5 * TABLE_ROW;

const PANES: Array<[number, Pane]> = [
  [
    0,
    {
      file: "daily_report.sql",
      status: (t) =>
        t < B.eight - 0.2 ? (
          <Pill>jar: $33</Pill>
        ) : (
          <Pill hot>
            {run.union.rows} sales · ${run.union.dollars}
          </Pill>
        ),
      height: () => codeHeight(3),
      body: (t) => (
        <CodeLines
          t={t}
          lines={report(false, {
            cols: B.flavor4 - 0.1,
            carts: B.carts4 - 0.1,
            union: B.union4 - 0.1,
          })}
        />
      ),
    },
  ],
  [
    cut(5),
    {
      file: "both carts, stacked by UNION",
      status: (t) =>
        t < BLOW0 - 0.1 ? (
          <Pill>{run.union_all.rows} rows in</Pill>
        ) : (
          <Pill hot>
            {run.union.rows} rows out · ${GONE} gone
          </Pill>
        ),
      height: () => cartsHeight,
      body: (t) => <Carts t={t} />,
    },
  ],
  [
    cut(9),
    {
      file: "daily_report.sql",
      status: (t) =>
        t < B.all + 0.3 ? (
          <Pill hot>
            {run.union.rows} sales · ${run.union.dollars}
          </Pill>
        ) : (
          <Pill hot>
            {run.union_all.rows} sales · ${run.union_all.dollars}
          </Pill>
        ),
      height: () => codeHeight(3),
      body: (t) => <CodeLines t={t} lines={report(true)} />,
    },
  ],
  [
    cut(11),
    {
      file: "coupons.sql",
      status: (t) =>
        t < B.two11 - 0.3 ? (
          <Pill>both mailing lists</Pill>
        ) : (
          <Pill hot>
            {run.coupons.union_all} coupons, {run.coupons.union} people
          </Pill>
        ),
      height: () => codeHeight(3),
      body: (t) => (
        <CodeLines
          t={t}
          lines={[
            [k("SELECT "), p("email"), k(" FROM "), p("pip_list")],
            [k("UNION ALL", { hotFrom: B.two11 - 0.3 })],
            [k("SELECT "), p("email"), k(" FROM "), p("mochi_list"), p(";")],
          ]}
        />
      ),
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
const OPEN_DY = 206;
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
        top: 252,
        textAlign: "center",
        ...SANS,
        fontSize: 88,
        fontWeight: 800,
        letterSpacing: "-0.05em",
        lineHeight: 1.0,
        color: "#F2F2F4",
        opacity: o,
        whiteSpace: "nowrap",
      }}
    >
      <span style={{ color: ACCENT }}>UNION</span> threw away
      <br />
      two ice creams
    </div>
  );
};

// Subtitles ---------------------------------------------------------------------------------
export const PHRASES: string[] = [
  "$33 in the jar, Pip,",
  "which is 10 ice creams.",
  "So why does your report say\nwe only sold eight?",
  "It wasn't my fault!",
  "A seagull swooped down\nand took two cones",
  "out of my hand\nwhile I was counting.",
  "Then he was a very\npolite thief,",
  "because he left\nthe exact change.",
  "Stop blaming the wildlife\nand read me your query.",
  "It takes the flavor\nand the price from both carts",
  "and stacks them together\nwith UNION.",
  "UNION doesn't just stack them.",
  "It works like a bouncer,",
  "and it throws out any row",
  "that's an exact copy\nof one it already let in.",
  "But we didn't have copies.",
  "Wait,",
  "I sold a $3 vanilla at noon,",
  "and you sold one at two.",
  "And we both sold\na $3 chocolate.",
  "You only gave it\nflavor and price,",
  "so it saw twins\nand kept one of each.",
  "$6, gone.",
  "Those were four\ncompletely different kids!",
  "The database doesn't\nknow about the kids,",
  "it only sees the columns\nyou give it.",
  "UNION ALL keeps every row,",
  "and it's faster, because\nit never hunts for copies.",
  "10 sales, $33!",
  "Okay, plain UNION\nis dead to me.",
  "You'll be back the day\nyou mail a coupon",
  "to both carts' customers",
  "and every regular gets two.",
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

export const UnionAllReel: React.FC = () => {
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
        src={staticFile("vr92/film.mp4")}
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
      <Audio src={staticFile("vr92/voice.mp3")} volume={1.1} />
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </div>
  );
};

// Sound: the things on screen ----------------------------------------------------------------
const at = (s: number) => Math.round(s * FPS);
type Cue = { at: number; name: string; gain?: number; playbackRate?: number };
const steps = (from: number, to: number, every: number, gain: number) =>
  Array.from(
    { length: Math.max(0, Math.floor((to - from) / every)) },
    (_, i) => ({
      at: at(from + 0.1 + i * every),
      name: `kenney/impactWood_light_00${i % 5}`,
      gain,
      playbackRate: 1.15,
    }),
  );
const CUES: Cue[] = [
  // Mochi taps the jar: coins inside.
  { at: at(0.35), name: "coin-clink", gain: 0.5 },
  { at: at(B.jar - 0.1), name: "coin-handle", gain: 0.45 },
  // The gull lifts off the post and settles.
  { at: at(B.swoop - 0.2), name: "plate-swish", gain: 0.35, playbackRate: 1.6 },
  { at: at(B.swoop + 0.35), name: "plate-swish", gain: 0.3, playbackRate: 1.8 },
  // Pip's walk to the crate, the run to the rail, the walk back.
  ...steps(WALK0, WALK1, 0.42, 0.4),
  ...steps(RUN0, RUN1, 0.26, 0.5),
  ...steps(BACKWALK0, BACKWALK1, 0.45, 0.35),
  // Ten slips off the spikes onto the tray, one by one.
  ...Array.from({ length: 10 }, (_, i) => ({
    at: at(STACK0 + 0.11 * i + 0.55),
    name: "kenney/tick_002",
    gain: 0.32,
    playbackRate: 1.3 + 0.03 * i,
  })),
  { at: at(STACK0), name: "plate-swish", gain: 0.3, playbackRate: 1.2 },
  // The copies light up, then blow away over the rail; then blow back.
  { at: at(B.vanilla - 0.1), name: "kenney/click_004", gain: 0.4 },
  { at: at(B.choc - 0.1), name: "kenney/click_004", gain: 0.4 },
  { at: at(BLOW0), name: "plate-swish", gain: 0.55, playbackRate: 0.8 },
  { at: at(B.gone - 0.1), name: "kenney/error_004", gain: 0.3 },
  { at: at(RETURN0), name: "plate-swish", gain: 0.5, playbackRate: 0.9 },
  { at: at(RETURN0 + 1.4), name: "kenney/tick_002", gain: 0.35 },
  { at: at(RETURN0 + 1.5), name: "kenney/confirmation_001", gain: 0.35 },
  // Pip's jump lands on the boards.
  { at: at(JUMP + 0.9), name: "land", gain: 0.5 },
  // Mochi walks back to her cart.
  ...steps(LEAVE0, LEAVE1, 0.45, 0.3),
];
