import type { ReactNode } from "react";
import { Easing, interpolate } from "remotion";
import run from "../../../curriculum/vertical/76-between-dates/runs/report-01.json";
import { theme } from "../../shared/brand/theme";
import { ACCENT } from "../../shared/vertical/palette";
import { STEMS, wordAt } from "./lines";

/**
 * The picture, drawn so the cause can be watched rather than read.
 *
 * - November is a calendar page. Each day holds a pile of coins, one coin for
 *   every $13,600 it sold, so Black Friday and Cyber Monday tower over it.
 * - The query's range is a fence. Its dates are linked to the fence posts.
 *   BETWEEN's end post stands at the first instant of the 30th, so Cyber
 *   Monday's tower stands outside.
 * - The 30th's square grows into a 24 hour clock. The post is the hand, at
 *   00:00, and every order on the dial is outside. Her 23:59:59 sweeps the hand
 *   round; the hairline left at the top opens into one second with 12 orders.
 * - The clock shrinks back into the 30th, and the end post slides one square
 *   right to the first instant of 1 December. The tower turns white as the
 *   fence takes it in, and 1 December's order stays outside.
 *
 * Orange is the fence and what it leaves out. Every number is from
 * `runs/report-01.json`.
 *
 * Layout, top down: the mark at 190, headline 248, query 372, calendar 520 to
 * 1152 (or the clock, 530 to 1130), post labels 1170, total 1222, captions on
 * the baseline at 1460. Nothing overlaps anything else at any frame.
 */
const S = (n: number) => STEMS[n - 1].startS;
export const B = {
  biggest: wordAt("biggest", S(2)),
  nov1: wordAt("1st", S(3)),
  nov30: wordAt("30th", S(3)),
  instant: wordAt("instant", S(4)),
  after: wordAt("after", S(4)),
  n4100: wordAt("4100", S(5)),
  easy: wordAt("easy", S(7)),
  t1159: wordAt("1159", S(7)),
  loses: wordAt("loses", S(8)),
  micro: wordAt("microseconds", S(8)),
  n12: wordAt("12", S(8) + 3),
  all: wordAt("all", S(9)),
  greater: wordAt("greater", S(10)),
  less: wordAt("less", S(10)),
  december: wordAt("december", S(10) + 4),
  million: wordAt("million", S(11)),
  good: wordAt("good", S(12)),
};
export const T = {
  edit: [B.t1159 - 0.3, B.t1159 + 0.9] as const,
  rewrite: [B.greater + 0.1, B.december - 0.6] as const,
};
export const RUN_1159 = T.edit[1] + 0.4;
export const RUN_HALF = B.million - 0.4;
export const TO_CLOCK = B.instant - 0.2;
export const SWEEP = RUN_1159;
export const TO_SECOND = B.loses - 0.1;
export const TO_MONTH = B.all - 0.2;
/** The end post slides from the 30th to 1 December as he says "less than December first". */
export const POST_MOVE = B.less;
export const COINS_IN = 0.05;

const EASE = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.45, 0, 0.55, 1) } as const;
const OUT = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) } as const;
const BACK = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.34, 1.4, 0.64, 1) } as const;
export const ease = (t: number, a: number, len: number) => interpolate(t, [a, a + len], [0, 1], EASE);
export const rise = (t: number, a: number, len = 0.3) => interpolate(t, [a, a + len], [0, 1], OUT);
const pop = (t: number, a: number, len = 0.35) => interpolate(t, [a, a + len], [0, 1], BACK);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

export const INK = "#F2F2F4";
export const DIM = "#8B8B93";
const TILE = "#16181E";
const EDGE = "#2A2C34";
export const MONO = { fontFamily: theme.monoFamily, fontVariantLigatures: "none" } as const;
const SYNTAX = { plain: "#D6D6DE", keyword: "#C792EA", string: "#C3E88D", op: "#89DDFF" };
export const money = (v: number, cents = true) =>
  `$${v.toLocaleString("en-US", { minimumFractionDigits: cents ? 2 : 0, maximumFractionDigits: cents ? 2 : 0 })}`;

// Where the clock is (the 30th grows into it) -------------------------------------
const CX = 540;
const CY = 830;
const R = 300;
/** 0 at the calendar, 1 at the clock. */
const clockness = (t: number) => ease(t, TO_CLOCK, 0.75) * (1 - ease(t, TO_MONTH, 0.75));

// The query -------------------------------------------------------------------------

const QX = 96;
const QY = 372;
const QF = 34;
const CH = QF * 0.6;

const Caret = () => (
  <span style={{ display: "inline-block", width: 16, height: QF, background: INK, verticalAlign: "-0.15em", marginLeft: 2 }} />
);
const colour = (text: string) =>
  text.split(/(>=|<|'[^']*'?)/).map((p, i) => (
    <span key={i} style={{ color: p.startsWith("'") ? SYNTAX.string : p === ">=" || p === "<" ? SYNTAX.op : SYNTAX.plain }}>
      {p}
    </span>
  ));

/** A date in the query, lit while it is being talked about. */
const DateToken: React.FC<{ text: string; lit: number }> = ({ text, lit }) => (
  <span
    style={{
      color: SYNTAX.string,
      borderRadius: 8,
      padding: "2px 4px",
      margin: "-2px -4px",
      background: `rgba(255,122,51,${0.22 * lit})`,
      boxShadow: lit > 0.01 ? `0 0 0 2px rgba(255,122,51,${0.9 * lit})` : undefined,
    }}
  >
    {text}
  </span>
);

export const Query: React.FC<{ t: number }> = ({ t }) => {
  const busy = (t >= T.edit[0] && t < T.edit[1]) || (t >= T.rewrite[0] && t < T.rewrite[1]);
  const litFrom = rise(t, B.nov1 - 0.1, 0.25) * (1 - rise(t, B.nov30 - 0.1, 0.25));
  const litTo = rise(t, B.nov30 - 0.1, 0.25) * (1 - rise(t, S(4), 0.3));
  if (t >= T.rewrite[0]) {
    const a = ">= '2026-11-01'";
    const b = "<  '2026-12-01'";
    const k = Math.round((a.length + b.length) * interpolate(t, T.rewrite, [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
    return (
      <div style={{ position: "absolute", top: QY - 14, left: QX, ...MONO, fontSize: QF, lineHeight: 1.36, whiteSpace: "pre" }}>
        <div>
          <span style={{ color: SYNTAX.keyword }}>WHERE </span>
          <span style={{ color: SYNTAX.plain }}>created_at </span>
          {colour(a.slice(0, k))}
          {busy && k < a.length ? <Caret /> : null}
        </div>
        <div>
          <span style={{ color: SYNTAX.keyword }}>  AND </span>
          <span style={{ color: SYNTAX.plain }}>created_at </span>
          {colour(b.slice(0, Math.max(0, k - a.length)))}
          {busy && k >= a.length ? <Caret /> : null}
        </div>
      </div>
    );
  }
  const add = t < T.edit[0] ? "" : " 23:59:59".slice(0, Math.round(9 * interpolate(t, T.edit, [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })));
  return (
    <div style={{ position: "absolute", top: QY, left: QX, ...MONO, fontSize: QF, whiteSpace: "pre" }}>
      <span style={{ color: SYNTAX.keyword }}>BETWEEN </span>
      <DateToken text="'2026-11-01'" lit={litFrom} />
      <span style={{ color: SYNTAX.keyword }}> AND </span>
      <DateToken text={`'2026-11-30${add}'`} lit={litTo} />
      {busy ? <Caret /> : null}
    </div>
  );
};
const FROM_X = QX + CH * (8 + 6);
const TO_X = QX + CH * (8 + 12 + 5 + 6);

// The calendar -------------------------------------------------------------------------

const GX = 96;
const GY = 520;
const TW = 120;
const GAP = 8;
const tile = (day: number) => {
  const i = day - 1;
  return { x: GX + (i % 7) * (TW + GAP), y: GY + Math.floor(i / 7) * (TW + GAP) };
};
const COIN_VALUE = 13600;
const coins = (v: number) => Math.max(1, Math.round(v / COIN_VALUE));
const COIN_STEP = 8;

/** When each coin lands in the opening: day by day, the big piles last and fastest. */
const coinLands = (day: number, i: number) => COINS_IN + 0.025 * day + i * (day === 27 || day === 30 ? 0.022 : 0.06);

/** How far orange a day's pile is: the 30th from the start, until the fence takes it in. */
const outside = (day: number, t: number) => (day === 30 ? 1 - ease(t, POST_MOVE + 0.25, 0.5) : 0);

const Pile: React.FC<{ day: number; x: number; base: number; t: number }> = ({ day, x, base, t }) => {
  const count = coins(run.per_day[day - 1]);
  const o = outside(day, t);
  const pulse = day === 30 ? Math.sin(Math.PI * Math.min(1, Math.max(0, (t - B.biggest) / 0.6))) : 0;
  return (
    <>
      {Array.from({ length: count }, (_, i) => {
        const land = coinLands(day, i);
        const k = rise(t, land, 0.28);
        if (k <= 0) return null;
        const y = base - 16 - i * COIN_STEP - (1 - k) * 90;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x - 32 + ((i * 7) % 5) - 2 - pulse * 3,
              top: y,
              width: 64 + pulse * 6,
              height: 16,
              borderRadius: "50%",
              opacity: k,
              background: `rgba(${lerp(230, 255, o)},${lerp(228, 122, o)},${lerp(222, 51, o)},${lerp(1, 0.28, o)})`,
              border: `2px solid rgba(${lerp(156, 255, o)},${lerp(154, 122, o)},${lerp(148, 51, o)},1)`,
            }}
          />
        );
      })}
    </>
  );
};

/** The fence around day 1 up to the notch at `lastRight` in the last row. */
const fencePath = (lastRight: number, pad = 7) => {
  const a = tile(1);
  const right = GX + 7 * (TW + GAP) - GAP + pad;
  const left = a.x - pad;
  const top = a.y - pad;
  const fullBottom = GY + 4 * (TW + GAP) - GAP + pad;
  const lastBottom = tile(29).y + TW + pad;
  return `M ${left} ${top} H ${right} V ${fullBottom} H ${lastRight} V ${lastBottom} H ${left} Z`;
};

const Post: React.FC<{ x: number; y: number; h: number; open: number; label: string; opacity?: number }> = ({ x, y, h, open, label, opacity = 1 }) => (
  <div style={{ position: "absolute", left: x - 5, top: y, width: 10, height: h, opacity }}>
    <div style={{ position: "absolute", inset: 0, borderRadius: 5, background: ACCENT, opacity: 1 - open }} />
    <div style={{ position: "absolute", inset: 0, borderRadius: 5, border: `3px solid ${ACCENT}`, opacity: open }} />
    <div style={{ position: "absolute", top: h + 6, left: -100, width: 210, textAlign: "center", whiteSpace: "nowrap", ...MONO, fontSize: 22, fontWeight: 700, color: ACCENT }}>
      {label}
    </div>
  </div>
);

export const Calendar: React.FC<{ t: number }> = ({ t }) => {
  const c = clockness(t);
  const fade = 1 - Math.min(1, c * 1.8);
  if (fade <= 0.01) return null;
  const half = t >= TO_MONTH;
  // The end post's place: the left edge of the 30th, then of 1 December.
  const move = half ? ease(t, POST_MOVE, 0.7) : 0;
  const postX = lerp(tile(30).x - GAP / 2, tile(31).x - GAP / 2, move);
  const lastRight = lerp(tile(29).x + TW + 7, tile(30).x + TW + 7, move);
  const draw = rise(t, 0.15, 0.9);
  const link = rise(t, 0.5, 0.5) * (1 - rise(t, T.rewrite[0], 0.3));
  const dec = tile(31);
  const p1 = tile(1);
  const p30 = tile(30);
  const decIn = half ? rise(t, TO_MONTH + 0.6, 0.4) : 0;
  return (
    <div style={{ opacity: fade }}>
      {/* Tiles first, then piles, then the day numbers on top of everything. */}
      {Array.from({ length: 31 }, (_, i) => {
        const d = i + 1;
        const p = tile(d);
        const show = d <= 30 ? 1 : decIn;
        if (show <= 0) return null;
        return (
          <div
            key={d}
            style={{
              position: "absolute",
              left: p.x,
              top: p.y,
              width: TW,
              height: TW,
              borderRadius: 14,
              background: d === 31 ? "transparent" : TILE,
              border: `2px ${d === 31 ? "dashed" : "solid"} ${EDGE}`,
              opacity: show,
            }}
          />
        );
      })}
      {Array.from({ length: 30 }, (_, i) => {
        const p = tile(i + 1);
        return <Pile key={i} day={i + 1} x={p.x + TW / 2} base={p.y + TW - 12} t={t} />;
      })}
      {Array.from({ length: 31 }, (_, i) => {
        const d = i + 1;
        const p = tile(d);
        const show = d <= 30 ? 1 : decIn;
        if (show <= 0) return null;
        const orange = (d === 30 && outside(30, t) > 0.5) || d === 31;
        return (
          <div
            key={d}
            style={{
              position: "absolute",
              left: p.x + 8,
              top: p.y + 7,
              padding: "1px 6px",
              borderRadius: 6,
              background: "rgba(22,24,30,0.92)",
              whiteSpace: "nowrap",
              ...MONO,
              fontSize: 22,
              color: orange ? ACCENT : DIM,
              fontWeight: d === 27 || d === 30 ? 700 : 400,
              opacity: show,
            }}
          >
            {d === 31 ? "Dec 1" : d}
          </div>
        );
      })}
      {/* 1 December's first order, at 00:00:00.000412: outside. */}
      {half ? (
        <div
          style={{
            position: "absolute",
            left: dec.x + TW / 2 - 32,
            top: dec.y + TW - 28 - (1 - pop(t, B.december - 0.1, 0.4)) * 40,
            width: 64,
            height: 16,
            borderRadius: "50%",
            border: `2px solid ${DIM}`,
            opacity: rise(t, B.december - 0.1, 0.3),
          }}
        />
      ) : null}
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        <path
          d={fencePath(lastRight)}
          pathLength={1}
          fill={`rgba(255,122,51,${0.05 * draw})`}
          stroke={ACCENT}
          strokeWidth={5}
          strokeLinejoin="round"
          strokeDasharray={1}
          strokeDashoffset={1 - draw}
        />
        <line x1={FROM_X} y1={QY + QF + 10} x2={p1.x - 2} y2={p1.y - 12} stroke={ACCENT} strokeWidth={2} strokeDasharray="6 8" opacity={0.6 * link} />
        <line x1={TO_X} y1={QY + QF + 10} x2={p30.x - GAP / 2} y2={p30.y - 20} stroke={ACCENT} strokeWidth={2} strokeDasharray="6 8" opacity={0.6 * link} />
      </svg>
      <Post
        x={postX}
        y={p30.y - 20}
        h={TW + 40}
        open={move}
        label={move < 0.5 ? "11-30 00:00" : "< 12-01 00:00"}
        opacity={half ? 1 : pop(t, 0.9, 0.35)}
      />
      {/* What the report says Cyber Monday made. */}
      {!half ? (
        <div
          style={{
            position: "absolute",
            left: dec.x + 8,
            top: dec.y + 30,
            width: TW,
            textAlign: "center",
            fontSize: 54,
            fontWeight: 800,
            letterSpacing: "-0.04em",
            color: ACCENT,
            opacity: rise(t, 1.2, 0.3),
            transform: `scale(${0.6 + 0.4 * pop(t, 1.2, 0.4)})`,
          }}
        >
          $0
        </div>
      ) : null}
    </div>
  );
};

// The 30th grows into the clock ------------------------------------------------------

/** The 30th's square on its way to the clock face, and back. */
export const Morph: React.FC<{ t: number }> = ({ t }) => {
  const c = clockness(t);
  if (c <= 0.001 || c >= 0.999) return null;
  const p = tile(30);
  const x = lerp(p.x, CX - R, c);
  const y = lerp(p.y, CY - R, c);
  const size = lerp(TW, 2 * R, c);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: size,
        height: size,
        borderRadius: lerp(14, R, c),
        background: "#14161C",
        border: `${lerp(2, 3, c)}px solid ${c < 0.5 ? ACCENT : EDGE}`,
      }}
    />
  );
};

/** Every ten orders on the 30th, as a dot on the dial at the hour it was placed. */
const DOTS = run.cyber_monday_per_hour.flatMap((count, h) =>
  Array.from({ length: Math.ceil(count / 10) }, (_, i) => {
    const f = Math.abs((Math.sin(h * 91.7 + i * 12.9898) * 43758.5453) % 1);
    const g = Math.abs((Math.sin(h * 17.3 + i * 78.233) * 12345.678) % 1);
    const frac = h === 23 ? 0.55 + 0.45 * f : f;
    return { angle: ((h + frac) / 24) * 360, r: 222 + 62 * g, seed: f };
  }),
);

const CountUp: React.FC<{ to: number; t: number; at: number; colour: string; label: string; opacity: number }> = ({ to, t, at, colour, label, opacity }) => {
  const k = interpolate(t, [at, at + 0.9], [0, 1], OUT);
  return (
    <div style={{ position: "absolute", left: CX - 190, width: 380, top: CY - 70, textAlign: "center", opacity }}>
      <div style={{ fontSize: 84, fontWeight: 800, letterSpacing: "-0.04em", color: colour }}>{Math.round(to * k).toLocaleString("en-US")}</div>
      <div style={{ ...MONO, fontSize: 28, color: DIM, whiteSpace: "nowrap" }}>{label}</div>
    </div>
  );
};

export const Clock: React.FC<{ t: number }> = ({ t }) => {
  const c = clockness(t);
  const on = interpolate(c, [0.75, 1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) * (1 - ease(t, TO_SECOND, 0.5));
  if (on <= 0.01) return null;
  const hand = interpolate(t, [SWEEP, SWEEP + 1.4], [0, 359.99], EASE);
  // As he says it, the dots turn orange clockwise from midnight.
  const swept = interpolate(t, [B.after, B.after + 1.3], [0, 360], EASE);
  const pt = (deg: number, r: number) => [CX + r * Math.sin((deg * Math.PI) / 180), CY - r * Math.cos((deg * Math.PI) / 180)];
  const [hx, hy] = pt(hand, R + 22);
  const dotsIn = rise(t, TO_CLOCK + 0.55, 0.6);
  return (
    <div style={{ opacity: on }}>
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        <circle cx={CX} cy={CY} r={R} fill="#14161C" stroke={EDGE} strokeWidth={3} />
        {Array.from({ length: 24 }, (_, h) => {
          const [x1, y1] = pt(h * 15, R - 14);
          const [x2, y2] = pt(h * 15, R);
          return <line key={h} x1={x1} y1={y1} x2={x2} y2={y2} stroke={DIM} strokeWidth={h % 6 === 0 ? 4 : 2} />;
        })}
        {DOTS.map((d, i) => {
          const [x, y] = pt(d.angle, d.r * (0.85 + 0.15 * dotsIn));
          const out = d.angle >= hand && d.angle <= swept;
          return <circle key={i} cx={x} cy={y} r={6} fill={out ? ACCENT : "#E6E4DE"} opacity={(out ? 0.95 : 0.85) * Math.max(0, Math.min(1, dotsIn * 1.5 - d.seed * 0.5))} />;
        })}
        <line x1={CX} y1={CY} x2={hx} y2={hy} stroke={ACCENT} strokeWidth={8} strokeLinecap="round" />
        <circle cx={CX} cy={CY} r={12} fill={ACCENT} />
      </svg>
      <div style={{ position: "absolute", left: CX - 140, top: CY - R - 58, width: 280, textAlign: "center", whiteSpace: "nowrap", ...MONO, fontSize: 26, color: INK }}>
        Nov 30, 00:00
      </div>
      <div style={{ position: "absolute", left: CX - 60, top: CY + R + 16, width: 120, textAlign: "center", ...MONO, fontSize: 26, color: DIM }}>12:00</div>
      <CountUp
        to={run.missing_from_between.count}
        t={t}
        at={B.n4100 - 0.15}
        colour={ACCENT}
        label="orders outside"
        opacity={rise(t, B.n4100 - 0.15, 0.3) * (1 - rise(t, SWEEP, 0.3))}
      />
      <CountUp to={run.between_235959.count} t={t} at={SWEEP + 0.3} colour={INK} label="orders inside" opacity={rise(t, SWEEP + 0.3, 0.4)} />
    </div>
  );
};

// The last second -------------------------------------------------------------------

const LAST = run.last_second_sample.map((ts) => Number(ts.slice(-9)) - 59);
const LX = 120;
const LW = 840;
const LY = 860;

export const LastSecond: React.FC<{ t: number }> = ({ t }) => {
  const open = ease(t, TO_SECOND + 0.15, 0.6);
  const on = (open > 0 ? 1 : 0) * (1 - ease(t, TO_MONTH - 0.1, 0.4));
  if (on <= 0.01) return null;
  // The hairline at the top of the clock opens into the line.
  const w = lerp(6, LW, open);
  const x = lerp(CX - 3, LX, open);
  const y = lerp(CY - R, LY, open);
  const details = rise(t, TO_SECOND + 0.6, 0.3);
  return (
    <div style={{ opacity: on }}>
      <div style={{ position: "absolute", left: 96, width: 888, top: 560, textAlign: "center", ...MONO, fontSize: 28, color: DIM, opacity: details }}>
        Nov 30, the last second
      </div>
      <div style={{ position: "absolute", left: x, top: y, width: w, height: 6, borderRadius: 3, background: "#3A3B42" }} />
      {Array.from({ length: 11 }, (_, i) => (
        <div
          key={i}
          style={{ position: "absolute", left: LX + (i / 10) * LW - 1, top: LY - (i % 5 === 0 ? 22 : 12), width: 3, height: i % 5 === 0 ? 50 : 30, background: "#4A4B52", opacity: details }}
        />
      ))}
      {LAST.map((f, i) => {
        const at = TO_SECOND + 0.7 + 0.16 * i;
        const k = pop(t, at, 0.35);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: LX + f * LW - 16,
              top: LY - 70 - (i % 3) * 56 - (1 - k) * 30,
              width: 32,
              height: 32,
              borderRadius: 16,
              background: ACCENT,
              opacity: rise(t, at, 0.15),
              transform: `scale(${Math.max(0, k)})`,
            }}
          />
        );
      })}
      <div style={{ position: "absolute", left: LX - 5, top: LY - 230 + (1 - details) * 40, width: 10, height: 300, borderRadius: 5, background: ACCENT, opacity: details }} />
      <div style={{ position: "absolute", left: LX - 90, top: LY + 84, width: 200, textAlign: "center", ...MONO, fontSize: 26, color: ACCENT, fontWeight: 700, opacity: details }}>
        23:59:59
      </div>
      <div style={{ position: "absolute", left: LX + LW - 110, top: LY + 84, width: 220, textAlign: "center", ...MONO, fontSize: 26, color: DIM, opacity: details }}>
        00:00:00
      </div>
      <div style={{ position: "absolute", left: 96, width: 888, top: 1030, textAlign: "center", whiteSpace: "nowrap", opacity: rise(t, B.n12 - 0.1, 0.4) }}>
        <span style={{ fontSize: 84, fontWeight: 800, letterSpacing: "-0.04em", color: ACCENT }}>{run.last_second.count}</span>
        <span style={{ ...MONO, fontSize: 30, color: DIM }}> orders outside</span>
      </div>
    </div>
  );
};

// The total ---------------------------------------------------------------------------

/** The report's total under the calendar. It counts up whenever a query runs. */
export const Total: React.FC<{ t: number }> = ({ t }) => {
  const c = clockness(t);
  const vis = 1 - Math.min(1, c * 2);
  // The old total goes when the month comes back; the new one counts up when she runs it.
  const before = t < TO_MONTH;
  const opacity = before ? vis * rise(t, 0.35, 0.3) : rise(t, RUN_HALF, 0.3);
  if (opacity <= 0.01) return null;
  const value = before
    ? Number(run.between.sum) * interpolate(t, [0.3, 1.4], [0, 1], OUT)
    : lerp(Number(run.between.sum), Number(run.half_open.sum), interpolate(t, [RUN_HALF, RUN_HALF + 1.0], [0, 1], OUT));
  return (
    <div
      style={{
        position: "absolute",
        left: 96,
        width: 888,
        top: 1222,
        textAlign: "center",
        opacity,
        fontSize: 72,
        fontWeight: 800,
        letterSpacing: "-0.03em",
        color: INK,
        fontFamily: theme.monoFamily,
        whiteSpace: "nowrap",
      }}
    >
      {money(value)}
    </div>
  );
};

export const Head: React.FC<{ t: number }> = ({ t }) => {
  const stage = t < B.easy - 0.3 ? 0 : t < TO_MONTH ? 1 : 2;
  const text: ReactNode = [
    <>
      Cyber Monday: <span style={{ color: ACCENT }}>$0</span>
    </>,
    <>End at 23:59:59?</>,
    <>All of November</>,
  ][stage];
  const at = [0, B.easy - 0.3, TO_MONTH][stage];
  const k = stage ? rise(t, at, 0.4) : 1;
  return (
    <div
      style={{
        position: "absolute",
        top: 248,
        left: 96,
        width: 888,
        fontSize: 88,
        fontWeight: 800,
        letterSpacing: "-0.05em",
        lineHeight: 1,
        whiteSpace: "nowrap",
        color: INK,
        opacity: k,
        transform: `translateY(${(1 - k) * 14}px)`,
      }}
    >
      {text}
    </div>
  );
};
