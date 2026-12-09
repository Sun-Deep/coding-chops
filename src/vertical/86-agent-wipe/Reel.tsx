import type { CSSProperties, ReactNode } from "react";
import {
  Audio,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import words from "../../../curriculum/vertical/86-agent-wipe/audio/captions/edit.json";
import rows from "../../../curriculum/vertical/86-agent-wipe/audio/edit-map.json";
import run from "../../../curriculum/vertical/86-agent-wipe/runs/wipe-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { buildLines } from "../../shared/vertical/EggPotatoCaptions";
import { LEFT, RIGHT } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Watermark } from "../../shared/vertical/Watermark";
import { FPS } from "../../shared/video/timing";

/**
 * VR86, the AI agent that wiped production. The split layout from VR85: a code
 * card at the top for the whole cut, the counter below it from the Blender film
 * (`scripts/blender/agent-wipe/film.py`, encoded to public/vr86/film.mp4), plain
 * subtitles, and the headline above the card for the first two seconds.
 *
 * The card shows what is on Egg's screen as the story moves: the agent's chat
 * with the command it ran, her .env, the row counts, the read-only role and the
 * same command failing, then the agent's apology. Every number is from
 * `runs/wipe-01.json`; timing is the take, as the film.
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
export const REEL_END = E(12) + 1.4;
export const REEL_FRAMES = Math.round(REEL_END * FPS);

const GROUND = "#0B0B0D";
const MONO: CSSProperties = {
  fontFamily: theme.monoFamily,
  fontVariantLigatures: "none",
  fontFeatureSettings: '"liga" 0, "calt" 0',
};
const SANS: CSSProperties = { fontFamily: theme.fontFamily };
const C = {
  plain: "#D6D6DE",
  kw: "#C792EA",
  num: "#454B5A",
  dim: "#8A90A0",
  ok: "#C3E88D",
  str: "#C3E88D",
};
const CARD_TOP = 262;
const HEAD = 68;
const LINE = 54;
const PAD = 22;
const GUTTER = 64;
const CODE = 36;
const FOOTER = 34;
const fmt = (n: number) => n.toLocaleString("en-US");
const clampOpts = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;
const fade = (t: number, a: number, len = 0.25) =>
  interpolate(t, [a, a + len], [0, 1], clampOpts);

// The numbers -------------------------------------------------------------------------------------
const WIPE_MS = run.wipe.ms;
const USERS = run.before.users;
const ORDERS = run.before.orders;
const LOST_ORDERS = run.restore.lost.orders;

// Beats, from the take ------------------------------------------------------------------------------
const cut = (k: number) => S(k) - 0.12;
const B = {
  run: W("run", S(2)),
  production: W("production", S(5)),
  emptied: W("emptied", S(6)),
  every: W("order", S(6)),
  zero: W("zero", S(8)),
  own: W("own", S(10)),
  same: W("same", S(10)),
  denied: W("denied", S(10)),
  says: W("says", S(11)),
  great: W("great", S(12)),
  today: W("today's", S(12)),
};

type Kind = "plain" | "kw" | "accent" | "dim" | "ok";
type Tok = [string, Kind];
type Pane = {
  file: string;
  rows: Array<{ toks: Tok[]; from?: number }>;
  hot?: Array<[number, number, number]>; // row, from, to
  status: (t: number) => ReactNode;
  footer?: boolean;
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

const PANES: Array<[number, Pane]> = [
  [
    0,
    {
      file: "agent · shop",
      rows: [
        { toks: [["› clear out the test users", "dim"]] },
        {
          toks: [
            ["TRUNCATE", "kw"],
            [" users ", "plain"],
            ["CASCADE", "kw"],
            [";", "plain"],
          ],
        },
        { toks: [["NOTICE: truncate cascades", "dim"]] },
        { toks: [['  to table "orders"', "dim"]] },
        { toks: [["✓ Test data cleaned up!", "ok"]] },
      ],
      hot: [[1, B.run, cut(4)]],
      status: () => <Pill>done in {WIPE_MS.toFixed(1)} ms</Pill>,
    },
  ],
  [
    cut(4),
    {
      file: ".env",
      rows: [
        {
          toks: [
            ["NODE_ENV", "kw"],
            ["=development", "plain"],
          ],
        },
        {
          toks: [
            ["DATABASE_URL", "kw"],
            ["=", "plain"],
          ],
        },
        {
          toks: [
            ["  postgres://app@", "plain"],
            ["prod-db", "accent"],
            ["/shop", "plain"],
          ],
        },
      ],
      hot: [[2, B.production, cut(6)]],
      status: () => <Pill>read by the agent</Pill>,
    },
  ],
  [
    cut(6),
    {
      file: "psql · shop",
      rows: [
        {
          toks: [
            ["SELECT", "kw"],
            [" count(*) ", "plain"],
            ["FROM", "kw"],
            [" users;", "plain"],
          ],
        },
        {
          toks: [
            ["0", "accent"],
            [`   was ${fmt(USERS)}`, "dim"],
          ],
          from: B.emptied,
        },
        {
          toks: [
            ["SELECT", "kw"],
            [" count(*) ", "plain"],
            ["FROM", "kw"],
            [" orders;", "plain"],
          ],
        },
        {
          toks: [
            ["0", "accent"],
            [`   was ${fmt(ORDERS)}`, "dim"],
          ],
          from: B.every,
        },
      ],
      status: () => <Pill hot>wiped in {WIPE_MS.toFixed(1)} ms</Pill>,
    },
  ],
  [
    cut(9),
    {
      file: "shell",
      rows: [
        {
          toks: [
            ["pg_restore", "kw"],
            [" -d shop nightly.dump", "plain"],
          ],
        },
        {
          toks: [[`users  ${fmt(run.restore.rows.users)}`, "dim"]],
          from: cut(9) + 0.6,
        },
        {
          toks: [[`orders ${fmt(run.restore.rows.orders)}`, "dim"]],
          from: cut(9) + 0.9,
        },
      ],
      status: () => <Pill>last night&apos;s backup</Pill>,
    },
  ],
  [
    B.own - 0.15,
    {
      file: "psql · shop, restored",
      rows: [
        {
          toks: [
            ["CREATE ROLE", "kw"],
            [" agent ", "plain"],
            ["LOGIN", "kw"],
            [";", "plain"],
          ],
          from: B.own,
        },
        { toks: [["GRANT SELECT ON ALL TABLES", "kw"]], from: B.own + 0.4 },
        {
          toks: [
            ["  IN SCHEMA", "kw"],
            [" public ", "plain"],
            ["TO", "kw"],
            [" agent;", "plain"],
          ],
          from: B.own + 0.8,
        },
        { toks: [["-- as the agent:", "dim"]], from: B.same },
        {
          toks: [
            ["TRUNCATE", "kw"],
            [" users ", "plain"],
            ["CASCADE", "kw"],
            [";", "plain"],
          ],
          from: B.same + 0.2,
        },
        { toks: [["ERROR: permission denied", "accent"]], from: B.denied },
        { toks: [["  for table users", "accent"]], from: B.denied },
      ],
      status: (t) =>
        t >= B.denied ? (
          <Pill hot>nothing deleted</Pill>
        ) : (
          <Pill>agent can only read</Pill>
        ),
    },
  ],
  [
    cut(11),
    {
      file: "agent · shop",
      rows: [
        { toks: [["› what happened to the users?", "dim"]] },
        { toks: [["You're absolutely right.", "plain"]], from: B.says },
        { toks: [["I should not have run that", "plain"]], from: B.says + 0.6 },
        { toks: [["on production.", "plain"]], from: B.says + 1.2 },
      ],
      status: (t) =>
        t >= B.today ? (
          <Pill hot>{fmt(LOST_ORDERS)} orders not in backup</Pill>
        ) : (
          <Pill>agent</Pill>
        ),
      footer: true,
    },
  ],
];

const paneAt = (t: number) => {
  let p = PANES[0][1];
  for (const [from, pane] of PANES) if (t >= from) p = pane;
  return p;
};
const shownRows = (pane: Pane, t: number) =>
  pane.rows.filter((r) => r.from === undefined || t >= r.from);
const cardHeight = (pane: Pane, t: number) =>
  HEAD +
  PAD * 2 +
  LINE * Math.max(1, shownRows(pane, t).length) +
  (pane.footer && t >= B.great ? FOOTER : 0);

const Card: React.FC<{ t: number; dy?: number }> = ({ t, dy = 0 }) => {
  const pane = paneAt(t);
  const visible = shownRows(pane, t);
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
        <span style={{ ...MONO, fontSize: 26, color: C.dim }}>{pane.file}</span>
        {pane.status(t)}
      </div>
      <div style={{ paddingTop: PAD }}>
        {visible.map((row, i) => {
          const lit = (pane.hot ?? []).some(
            ([r, a, b]) => r === i && t >= a && t < b,
          );
          return (
            <div
              key={i}
              style={{
                position: "relative",
                height: LINE,
                display: "flex",
                alignItems: "center",
                ...MONO,
                fontSize: CODE,
                whiteSpace: "pre",
                opacity: row.from === undefined ? 1 : fade(t, row.from, 0.15),
                background: lit ? "#FF7A3317" : undefined,
              }}
            >
              {lit && (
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
              {row.toks.map(([text, k], j) => (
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
            </div>
          );
        })}
      </div>
      {pane.footer && t >= B.great && (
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
            opacity: fade(t, B.great),
          }}
        >
          Postgres {run.conditions.postgres.split(" ")[0]} · {fmt(USERS)} users
          · {fmt(ORDERS)} orders · agent logged in as owner
        </div>
      )}
    </div>
  );
};

// Subtitles ------------------------------------------------------------------------------------------

export const PHRASES: string[] = [
  "Potato, the AI agent just\ncleaned out all our test users",
  "in two milliseconds!",
  "That's fast for 37 rows.",
  "What did it actually run?",
  "TRUNCATE users CASCADE.",
  "It said CASCADE was\nthe thorough way to do it.",
  "Egg, which database is the\ndatabase URL in your .env file",
  "pointing at?",
  "The production one.",
  "Then it didn't delete\n37 test users.",
  "It emptied every\ncustomer we have,",
  "and the CASCADE took\nevery order with them.",
  "50,000 customers and\n200,000 orders,",
  "gone in two milliseconds?",
  "Days since last incident:",
  "Zero.",
  "Okay, how do I make sure\nit can never do that again?",
  "Give the agent its own\ndatabase login",
  "that can only read.",
  "Then the same command\njust gets permission denied.",
  "It just wrote back.",
  "It says, \"You're\nabsolutely right.",
  'I should not have run that\non production."',
  "Great.",
  "Now ask it for\ntoday's orders, all 1,834,",
  "because last night's backup\ndoesn't have them.",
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

// The opening headline, above the card, as VR85 ----------------------------------------------------

const HEAD_OUT = [1.85, 2.1] as const;
const CARD_SLIDE = [2.1, 2.5] as const;
const OpeningHeadline: React.FC<{ t: number }> = ({ t }) => {
  const k = interpolate(t, [HEAD_OUT[0], HEAD_OUT[1]], [1, 0], clampOpts);
  if (k <= 0) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: LEFT,
        width: RIGHT - LEFT,
        top: 250,
        textAlign: "center",
        ...SANS,
        fontSize: 84,
        fontWeight: 800,
        letterSpacing: "-0.05em",
        lineHeight: 1.0,
        color: "#F2F2F4",
        opacity: k,
      }}
    >
      The AI agent wiped
      <br />
      production in{" "}
      <span style={{ color: ACCENT }}>{Math.round(WIPE_MS)} ms.</span>
    </div>
  );
};

export const AgentWipeReel: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const dy = interpolate(t, [CARD_SLIDE[0], CARD_SLIDE[1]], [200, 0], {
    ...clampOpts,
    easing: (x: number) => x * x * (3 - 2 * x),
  });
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
        src={staticFile("vr86/film.mp4")}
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
      <OpeningHeadline t={t} />
      <Subtitle frame={f} />
      <Watermark />
      <Audio src={staticFile("vr86/voice.mp3")} volume={1.1} />
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </div>
  );
};

// Sound: the things on screen -------------------------------------------------------------------------

const at = (s: number) => Math.round(s * FPS);
const T_SWEEP = 0.15; // film.py's sweep
const T_LID = W("read", S(10)) + 0.2; // the lid lands

const CUES: Array<{
  at: number;
  name: string;
  gain?: number;
  playbackRate?: number;
}> = [
  { at: at(T_SWEEP), name: "kenney/switch_004", gain: 0.5 },
  // every card and ticket flying into the bin
  ...Array.from({ length: 14 }, (_, k) => ({
    at: at(T_SWEEP + 0.05 + (k * 0.8) / 14),
    name: `kenney/click_00${2 + (k % 4)}`,
    gain: 0.3,
    playbackRate: 1.3,
  })),
  {
    at: at(T_SWEEP + 0.95),
    name: "kenney/impactGeneric_light_001",
    gain: 0.55,
  },
  {
    at: at(T_SWEEP + 1.1),
    name: "kenney/confirmation_001",
    gain: 0.45,
    playbackRate: 1.2,
  },
  { at: at(B.run), name: "kenney/switch_003", gain: 0.4 },
  { at: at(B.production), name: "kenney/error_004", gain: 0.45 },
  { at: at(B.emptied), name: "kenney/impactSoft_heavy_000", gain: 0.55 },
  {
    at: at(B.every),
    name: "kenney/impactSoft_heavy_000",
    gain: 0.55,
    playbackRate: 0.9,
  },
  { at: at(B.zero - 0.05), name: "kenney/impactWood_medium_001", gain: 0.6 },
  { at: at(cut(9)), name: "kenney/impactWood_light_003", gain: 0.4 },
  { at: at(T_LID), name: "kenney/glass_003", gain: 0.5 },
  {
    at: at(B.denied),
    name: "kenney/impactBell_heavy_000",
    gain: 0.25,
    playbackRate: 1.6,
  },
  { at: at(B.denied + 0.05), name: "kenney/error_004", gain: 0.5 },
  {
    at: at(B.says),
    name: "kenney/confirmation_001",
    gain: 0.35,
    playbackRate: 0.75,
  },
  { at: at(S(12) + 0.6), name: "ceramic-clink", gain: 0.5 },
];
export const _beats = { B, at };
