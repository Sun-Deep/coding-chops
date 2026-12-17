import type { CSSProperties } from "react";
import {
  Audio,
  interpolate,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
} from "remotion";
import words from "../../../curriculum/vertical/93-knight-capital/audio/captions/edit.json";
import rows from "../../../curriculum/vertical/93-knight-capital/audio/edit-map.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { buildLines } from "../../shared/vertical/EggPotatoCaptions";
import { ACCENT } from "../../shared/vertical/palette";
import { Watermark } from "../../shared/vertical/Watermark";
import { FPS } from "../../shared/video/timing";

/**
 * VR93, Forty-Five Minutes: the Knight Capital film, a docu-drama from the
 * SEC's 2013 order (Release No. 34-70694). Pip and Mochi play fictional
 * stand-ins; a narrator tells the true story.
 *
 * The picture (`scripts/blender/knight-capital/film.py`, encoded to
 * public/vr93/film.mp4) fills a cinema frame from y 400 down. The band above
 * it carries the frame-0 headline, then the scene cards, and a live clock and
 * loss counter for the whole film. The counter runs at the average rate,
 * $460 million over about 45 minutes, and the end card says so.
 */

type Row = { speaker: string; startS: number; endS: number; label: string };
type Word = { text: string; startMs: number; endMs: number };
const R = rows as Row[];
const Wd = words as Word[];
export const KNIGHT_END = R[R.length - 1].endS + 5.0;
export const KNIGHT_FRAMES = Math.ceil(KNIGHT_END * FPS);

const GROUND = "#0B0B0D";
const LOSS = theme.colors.loss;
const MONO: CSSProperties = {
  fontFamily: theme.monoFamily,
  fontVariantLigatures: "none",
};
const SANS: CSSProperties = { fontFamily: theme.fontFamily };
const clampOpts = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

// Clips and words ----------------------------------------------------------------------------
const S = (k: number) => R[k - 1].startS;
const E = (k: number) => R[k - 1].endS;
const bare = (x: string) => x.toLowerCase().replace(/[^a-z0-9]/g, "");
const W = (text: string, after = 0) => {
  const w = Wd.find(
    (x) => x.startMs / 1000 >= after - 0.05 && bare(x.text) === bare(text),
  );
  if (!w) throw new Error(`no word ${text} after ${after}`);
  return w.startMs / 1000;
};
const BELL = E(12) + 0.35;
const COST_END = E(18) + 0.9;
const ease = (t: number, a: number, b: number) => {
  const p = Math.max(0, Math.min(1, (t - a) / (b - a)));
  return p * p * (3 - 2 * p);
};

// The average rate: $460 million over about 45 minutes (SEC order ¶17).
const PER_SECOND = 460_000_000 / (45 * 60);
const OPEN = 9 * 3600 + 30 * 60;
const STOP = 10 * 3600 + 15 * 60;
const at = (h: number, m: number) => h * 3600 + m * 60;

// Scenes: what the band says, and where the story clock is. Present-day
// scenes set the clock; flashbacks keep it running from the last one, so the
// money never stops draining. The bell starts the crash over at 9:30 and the
// clock races to 10:15 by the cost.
type Scene = { from: number; card: string; clock?: number; era?: "past" };
const SCENES: Scene[] = [
  { from: 0, card: "WALL STREET, 2012", clock: at(9, 31) },
  { from: S(4) - 0.1, card: "WALL STREET · 1 AUGUST 2012" },
  { from: S(4) + 5.0, card: "KNIGHT CAPITAL · 1 AUGUST 2012" },
  { from: S(5) - 0.1, card: "2003", era: "past" },
  { from: S(6) - 0.1, card: "1 AUGUST 2012", clock: at(9, 37) },
  { from: S(8) - 0.1, card: "2005", era: "past" },
  { from: E(8) + 0.05, card: "1 AUGUST 2012", clock: at(9, 42) },
  { from: S(9) - 0.1, card: "JULY 2012", era: "past" },
  { from: E(11) + 0.05, card: "1 AUGUST 2012", clock: at(9, 47) },
  { from: S(12) - 0.1, card: "1 AUGUST 2012 · 8:01 AM", era: "past" },
  { from: E(12) + 0.1, card: "9:30 AM · THE MARKET OPENS", clock: OPEN },
];
const sceneAt = (t: number) => {
  let k = 0;
  SCENES.forEach((x, i) => {
    if (t >= x.from) k = i;
  });
  return k;
};
const clockAt = (t: number) => {
  if (t >= E(12) + 0.1) {
    // The crash, from the bell to the cost: 45 minutes in a few dozen seconds.
    const k =
      ease(t, BELL, S(18) + 0.2) * 0.25 +
      0.75 * Math.max(0, Math.min(1, (t - BELL) / (S(18) + 0.2 - BELL)));
    return OPEN + (STOP - OPEN) * k;
  }
  let base = SCENES[0].clock!;
  let from = 0;
  for (const x of SCENES) {
    if (x.from > t) break;
    if (x.clock !== undefined) {
      base = x.clock;
      from = x.from;
    }
  }
  return base + (t - from);
};
const fmtClock = (s: number) => {
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = Math.floor(s % 60);
  return `${h}:${String(m).padStart(2, "0")}:${String(sec).padStart(2, "0")} AM`;
};
const lossAt = (clock: number) =>
  Math.max(0, Math.min(STOP, clock) - OPEN) * PER_SECOND;
const fmtMoney = (v: number) => `-$${Math.round(v).toLocaleString("en-US")}`;

const FILM_TOP = 400;
const FILM_H = 1120;

const Band: React.FC<{ t: number }> = ({ t }) => {
  const k = sceneAt(t);
  const sc = SCENES[k];
  const clock = clockAt(t);
  const loss = lossAt(clock);
  const hook = t < S(4) - 0.1;
  const past = sc.era === "past";
  const appear = Math.min(1, (t - sc.from) / 0.25);
  if (t >= S(18) - 0.1) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 232,
        width: 1080,
        height: FILM_TOP - 232,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
      }}
    >
      <div
        style={{
          ...MONO,
          fontSize: 24,
          letterSpacing: "0.24em",
          color: "#A8AEBD",
          opacity: appear,
          whiteSpace: "nowrap",
        }}
      >
        {hook ? "WALL STREET, 2012" : past ? "FLASHBACK" : sc.card}
      </div>
      <div
        style={{
          ...SANS,
          fontSize: past ? (sc.card.length > 12 ? 66 : 96) : 88,
          fontWeight: 800,
          letterSpacing: "-0.04em",
          lineHeight: 1.0,
          marginTop: 8,
          color: past ? "#E9E4D8" : LOSS,
          fontVariantNumeric: "tabular-nums",
          whiteSpace: "nowrap",
        }}
      >
        {hook ? "-$10,000,000 / MIN" : past ? sc.card : fmtMoney(loss)}
      </div>
      <div
        style={{
          ...MONO,
          marginTop: 10,
          fontSize: 26,
          display: "flex",
          gap: 28,
          fontVariantNumeric: "tabular-nums",
          whiteSpace: "nowrap",
        }}
      >
        <span style={{ color: "#D7DAE2" }}>{fmtClock(clock)}</span>
        <span style={{ color: LOSS }}>
          {hook || past ? fmtMoney(loss) : "since 9:30"}
        </span>
      </div>
    </div>
  );
};

// The cost, on black: one number per phrase, at the largest size on screen.
const COST = [
  { at: W("two", S(18)), big: "212", small: "customer orders" },
  { at: W("four", S(18)), big: "4,000,000", small: "trades" },
  { at: W("three", S(18)), big: "397,000,000", small: "shares" },
  {
    at: W("loss", S(18)),
    big: "-$460,000,000",
    small: "lost in about 45 minutes",
    loss: true,
  },
];
const Cost: React.FC<{ t: number }> = ({ t }) => {
  if (t < S(18) - 0.1 || t >= COST_END) return null;
  return (
    <div style={{ position: "absolute", inset: 0, background: "#050505" }}>
      <div
        style={{
          position: "absolute",
          top: 300,
          width: 1080,
          textAlign: "center",
          ...MONO,
          fontSize: 26,
          letterSpacing: "0.24em",
          color: "#A8AEBD",
        }}
      >
        10:15 AM · IT STOPS
      </div>
      {COST.map((c, i) => {
        const o = Math.min(1, Math.max(0, (t - c.at + 0.1) / 0.25));
        return (
          <div
            key={c.big}
            style={{
              position: "absolute",
              top: 400 + i * 205,
              width: 1080,
              textAlign: "center",
              opacity: o,
              transform: `translateY(${(1 - o) * 12}px)`,
            }}
          >
            <div
              style={{
                ...SANS,
                fontSize: c.loss ? 120 : 104,
                fontWeight: 800,
                letterSpacing: "-0.045em",
                lineHeight: 1.0,
                color: c.loss ? LOSS : "#F2F2F4",
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {c.big}
            </div>
            <div
              style={{ ...MONO, fontSize: 28, color: "#A8AEBD", marginTop: 8 }}
            >
              {c.small}
            </div>
          </div>
        );
      })}
    </div>
  );
};

const EndCard: React.FC<{ t: number }> = ({ t }) => {
  const from = E(21) + 0.15;
  if (t < from) return null;
  const o = Math.min(1, (t - from) / 0.4);
  const lines = [
    "Delete code you don't use.",
    "Never give an old flag a new job.",
    "Let a script check every server.",
  ];
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: "#050505",
        opacity: o,
      }}
    >
      {lines.map((l, i) => (
        <div
          key={l}
          style={{
            position: "absolute",
            top: 520 + i * 120,
            width: 1080,
            textAlign: "center",
            ...SANS,
            fontSize: 56,
            fontWeight: 800,
            letterSpacing: "-0.03em",
            color: i === 0 ? ACCENT : "#F2F2F4",
            opacity: Math.min(1, Math.max(0, (t - from - 0.3 - i * 0.6) / 0.3)),
          }}
        >
          {l}
        </div>
      ))}
      <div
        style={{
          position: "absolute",
          top: 1060,
          left: 140,
          width: 800,
          textAlign: "center",
          ...MONO,
          fontSize: 22,
          lineHeight: 1.5,
          color: "#8A90A0",
        }}
      >
        Based on the SEC's 2013 order on Knight Capital (Release 34-70694).
        Characters are fictional. The loss counter shows the average rate.
      </div>
    </div>
  );
};

// Subtitles ---------------------------------------------------------------------------------
export const PHRASES: string[] = [
  "This Wall Street giant\nis bleeding money,",
  "all because someone updated seven\nof its servers instead of eight.",
  "Pip, we're buying and selling\nmillions of shares nobody asked for,",
  "and there's no button to stop it!",
  "That can't be us.",
  "The new code went out last week\nwithout a single error.",
  "It's the first of August, 2012,\nat Knight Capital,",
  "which handles about one in ten\nstock trades in America.",
  "By the time this stops,\nit will have lost $460 million,",
  "and the cause has been sitting\non its servers for nine years.",
  "In 2003, Knight stopped using\nan old feature called Power Peg,",
  "but nobody deleted the code.",
  "It stayed on the servers, switched off,\nwaiting for a flag to say yes.",
  "Pip, how many servers\ndid you put the new code on?",
  "All eight... I think.",
  "Two years later,\nsomeone moved the check",
  "that told it to stop\nonce an order was filled,",
  "and nobody tested it again\nbecause nobody planned to run it.",
  "In July 2012, the team wrote\nnew code for a new trading program,",
  "and to switch it on,\nthey reused Power Peg's old flag.",
  "That's the new code copied\nto every server,",
  "so we're ready for launch day.",
  "There were eight servers.",
  "The new code reached seven of them.",
  "Nobody checked the eighth,\nand the report never says why.",
  "At 8:01 on launch morning,\nKnight's systems started emailing",
  'a warning that said\n"Power Peg disabled."',
  "Ninety-seven of them arrived\nbefore the market opened,",
  "and nobody acted on a single one.",
  "At 9:30, the orders came in\nwith the flag set to yes.",
  "Seven servers ran the new code.",
  "The eighth woke up Power Peg,",
  "and with its stop check gone,\nit kept firing orders into the market",
  "for every order it received.",
  "We've traded millions of shares\nin a few minutes,",
  "so where's the switch\nthat turns this off?",
  "There isn't one,",
  "so let's roll back the new code\nand put everything back the way it was.",
  "They took the new code off\nthe seven healthy servers,",
  "but the flag still said yes,\nand the old code was still underneath,",
  "so now all eight servers\nwere running Power Peg.",
  "Pip, it's getting faster.",
  "What did you just do?",
  "When it finally stopped,",
  "two hundred and twelve customer orders\nhad turned into four million trades,",
  "three hundred and ninety-seven\nmillion shares,",
  "and a loss of four hundred\nand sixty million dollars.",
  "All of that because\nof one server we forgot.",
  "And code nobody deleted,",
  "and an old flag we gave a new job.",
  "Less than a year later, Knight Capital\nno longer existed on its own.",
  "The code that ended it\nhad been switched off since 2003",
  "and nobody deleted it.",
];
const LINES = buildLines(PHRASES, Wd, R[R.length - 1].endS);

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
        left: 120,
        width: 840,
        bottom: 1920 - 1460,
        textAlign: "center",
        whiteSpace: "pre-line",
        opacity: o,
        ...SANS,
        fontSize: 42,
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

export const KnightCapitalReel: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const sc = SCENES[sceneAt(t)];
  // The 2003 and 2005 flashbacks are drained of colour.
  const dusty = sc.era === "past" && (sc.card === "2003" || sc.card === "2005");
  const filter = dusty ? "saturate(0.22) sepia(0.18) contrast(0.95)" : "none";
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
        src={staticFile("vr93/film.mp4")}
        muted
        style={{
          position: "absolute",
          left: 0,
          top: FILM_TOP,
          width: 1080,
          height: FILM_H,
          filter,
        }}
      />
      {/* The film's top edge softens into the band; its bottom into the subtitles. */}
      <div
        style={{
          position: "absolute",
          left: 0,
          top: FILM_TOP,
          width: 1080,
          height: 60,
          background: `linear-gradient(${GROUND}, ${GROUND}00)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 1280,
          width: 1080,
          height: 640,
          background: `linear-gradient(${GROUND}00 0px, ${GROUND}C7 160px, ${GROUND} 300px)`,
        }}
      />
      <Band t={t} />
      <Cost t={t} />
      <EndCard t={t} />
      <Subtitle frame={f} />
      <Watermark />
      <Audio src={staticFile("vr93/voice.mp3")} volume={1.15} />
      <Audio
        src={staticFile("vr93/score.mp3")}
        volume={(fr) => scoreLevel(fr / FPS)}
      />
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </div>
  );
};

// Sound -------------------------------------------------------------------------------------
// The score ducks under every line, swells in the gaps, stops dead on the last
// number of the cost, and comes back soft for the ending.
const speaking = (t: number) =>
  R.some((r) => t >= r.startS - 0.15 && t < r.endS + 0.15);
const scoreLevel = (t: number) => {
  const base = speaking(t) ? 0.22 : 0.5;
  const crash = t >= BELL && t < S(18) ? 0.08 : 0;
  const dead = t >= E(18) && t < COST_END ? 0 : 1;
  const after = t >= COST_END ? 0.7 : 1;
  const fadeIn = Math.min(1, t / 0.6);
  return (base + crash) * dead * after * fadeIn;
};

const fr = (s: number) => Math.round(s * FPS);
type Cue = { at: number; name: string; gain?: number; playbackRate?: number };
const WALK0 = S(10) - 1.2;
const WALK1 = S(10) + 3.6;
const rackGreen = [3, 4, 5, 6].map(
  (i) => WALK0 + ((0.5 * (i - 3) + 0.25) / 1.8) * (WALK1 - WALK0),
);
const T_ALL16 = W("all", S(16) + 3);
const CUES: Cue[] = [
  // Alarms on the floor in the hook, and again once the crash runs.
  ...Array.from({ length: 8 }, (_, i) => ({
    at: fr(0.2 + i * 1.9),
    name: "kenney/error_004",
    gain: 0.16,
    playbackRate: 0.7,
  })),
  ...Array.from({ length: 10 }, (_, i) => ({
    at: fr(BELL + 6 + i * 2.6),
    name: "kenney/error_004",
    gain: 0.14,
    playbackRate: 0.7,
  })),
  // 2003: the box slides in, the lever drops.
  { at: fr(S(5)), name: "kenney/impactGeneric_light_001", gain: 0.4 },
  { at: fr(W("stopped", S(5)) - 0.1), name: "kenney/switch_004", gain: 0.5 },
  // 2005: the STOP block is pulled out.
  { at: fr(W("moved", S(8)) - 0.1), name: "kenney/click_005", gain: 0.5 },
  // July 2012: the FLAG lever, then each rack clicking green.
  {
    at: fr(W("reused", S(9)) - 0.2),
    name: "kenney/switch_003",
    gain: 0.55,
    playbackRate: 0.8,
  },
  ...rackGreen.map((x) => ({
    at: fr(x),
    name: "kenney/switch_003",
    gain: 0.35,
  })),
  // 8:01: the emails arriving.
  ...Array.from({ length: 12 }, (_, i) => ({
    at: fr(S(12) + 0.6 + i * 0.75),
    name: "kenney/tick_002",
    gain: 0.25,
    playbackRate: 1.5,
  })),
  // The opening bell.
  ...[0, 0.32, 0.64, 0.96].map((d) => ({
    at: fr(BELL - 0.2 + d),
    name: "kenney/impactBell_heavy_000",
    gain: 0.5,
  })),
  // The rollback: each rack turning, like dominoes.
  ...Array.from({ length: 7 }, (_, i) => ({
    at: fr(T_ALL16 - 0.4 + 0.28 * i),
    name: "kenney/switch_004",
    gain: 0.4,
    playbackRate: 0.9,
  })),
  // The cost: a low hit per number, and the boom that ends it.
  ...COST.map((c) => ({
    at: fr(c.at - 0.05),
    name: "kenney/impactSoft_heavy_000",
    gain: 0.45,
  })),
  {
    at: fr(E(18) + 0.05),
    name: "kenney/impactSoft_heavy_000",
    gain: 0.7,
    playbackRate: 0.7,
  },
  // The smash cut to black before the end card.
  {
    at: fr(E(21) + 0.15),
    name: "kenney/impactSoft_heavy_000",
    gain: 0.6,
    playbackRate: 0.8,
  },
];
