import type { CSSProperties, ReactNode } from "react";
import {
  Audio,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import words from "../../../curriculum/vertical/88-phone-book/audio/captions/edit.json";
import rows from "../../../curriculum/vertical/88-phone-book/audio/edit-map.json";
import run from "../../../curriculum/vertical/88-phone-book/runs/search-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { buildLines } from "../../shared/vertical/EggPotatoCaptions";
import { LEFT, RIGHT } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Watermark } from "../../shared/vertical/Watermark";
import { FPS } from "../../shared/video/timing";

/**
 * VR88, binary search on a million-name phone book, the first episode of
 * Moose and Bean. The split layout: the bodega counter from the Blender film
 * (`scripts/blender/phone-book/film.py`, encoded to public/vr88/film.mp4)
 * under a code card, plain subtitles, and a headline over the opening.
 *
 * The card follows the story: Bean's loop reading from the first name, with
 * the names he says; Moose's binary search, each look's middle name and how
 * many names are left; the two counts and times side by side; what an index
 * is; and the first name in the book, where the loop wins. Every name, count
 * and time is from `runs/search-01.json`, timed to the take as the film is.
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
export const REEL_END = E(16) + 1.4;
export const REEL_FRAMES = Math.round(REEL_END * FPS);

const GROUND = "#0B0B0D";
const MONO: CSSProperties = {
  fontFamily: theme.monoFamily,
  fontVariantLigatures: "none",
  fontFeatureSettings: '"liga" 0, "calt" 0',
};
const SANS: CSSProperties = { fontFamily: theme.fontFamily };
// Editor colours, as VR74 set them: keywords, strings, numbers, comments.
const C = {
  plain: "#D6D6DE",
  kw: "#C792EA",
  str: "#C3E88D",
  numlit: "#F78C6C",
  fn: "#82AAFF",
  com: "#6B7385",
  num: "#454B5A",
  dim: "#8A90A0",
};
const CARD_TOP = 262;
const HEAD = 68;
const PAD = 22;
const GUTTER = 64;
const FOOTER = 34;
const clampOpts = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;
const fade = (t: number, a: number, len = 0.25) =>
  interpolate(t, [a, a + len], [0, 1], clampOpts);
const n = (v: number) => v.toLocaleString("en-US");

// The run ------------------------------------------------------------------------------------------
const TARGET = run.target.name;
const FIRST = run.first.name;
const STEPS = run.target.binary.steps;
const LINEAR = run.target.linear.looks;
const BINARY = run.target.binary.looks;
const FIRST_LINEAR = run.first.linear.looks;
const FIRST_BINARY = run.first.binary.looks;
const MS = run.timing;
if (
  TARGET !== "Walter, Mary" ||
  LINEAR !== 985568 ||
  BINARY !== 20 ||
  FIRST_LINEAR !== 1 ||
  FIRST_BINARY !== 19 ||
  STEPS[0].name !== "Lin, Woody"
)
  throw new Error("the run changed: check the script and the card");
const BOOK_START = ["Aaron, Aaron", "Aaron, Adam", "Aaron, Adlai"];
const usText = (ms: number) =>
  ms >= 0.1 ? `${ms.toFixed(2)} ms` : `${(ms * 1000).toFixed(2)} µs`;

// Beats, from the take, the same as film.py ------------------------------------------------------
const cut = (k: number) => S(k) - 0.12;
const after1 = W("after", S(6));
const after2 = W("after", after1 + 0.05);
const after3 = W("after", after2 + 0.05);
const LOOKS: number[] = [
  W("lin", S(4)),
  W("reiner", S(6)),
  W("starbuck", S(6)),
  W("toft", S(6)),
];
{
  // Line 8: fifteen more looks, quicker and quicker, as film.py lays them out.
  const a = S(8) + 0.5;
  const b = E(8) - 0.25;
  for (let i = 0; i < 15; i++) LOOKS.push(a + (b - a) * (i / 14) ** 0.85);
}
LOOKS.push(W("walter", S(9)));
const B = {
  watch: W("watch", S(4)),
  useless: W("useless", S(4)),
  after1,
  after2,
  after3,
  readAaron: W("aaron", S(3)),
  readAdam: W("adam", S(3)),
  readAdlai: W("adlai", S(3)),
  twenty: W("20", S(9)),
  binary: W("binary", S(11)),
  sorted: W("sorted", S(13)),
  index: W("index", S(13)),
  copy: W("sorted", W("index", S(13))),
  query: W("query", S(13)),
  one: W("one", S(16)),
};

type Kind = keyof typeof C | "accent";
type Tok = [string, Kind];
type Pane = {
  file: string;
  size?: number;
  rows: Array<{ toks: Tok[] | ((t: number) => Tok[]); from?: number }>;
  hot?: Array<[number, number, number]>; // row, from, to
  status: (t: number) => ReactNode;
  footer?: (t: number) => string | null;
};
const lineFor = (p: Pane) => ((p.size ?? 36) >= 34 ? 54 : 46);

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

const lookAt = (t: number) => LOOKS.filter((x) => t >= x - 0.02).length;

const PANES: Array<[number, Pane]> = [
  [
    0,
    {
      // Bean: from the first name, one at a time.
      file: "bean.js · the phone book",
      rows: [
        {
          toks: [
            ["for", "kw"],
            [" (", "plain"],
            ["const", "kw"],
            [" name ", "plain"],
            ["of", "kw"],
            [" book) {", "plain"],
          ],
        },
        {
          toks: [
            ["  if", "kw"],
            [" (name === ", "plain"],
            [`"${TARGET}"`, "str"],
            [")", "plain"],
          ],
        },
        {
          toks: [
            ["    ", "plain"],
            ["return", "kw"],
            [" name;", "plain"],
          ],
        },
        { toks: [["}", "plain"]] },
        {
          toks: (t) => {
            const said = [B.readAaron, B.readAdam, B.readAdlai].filter(
              (x) => t >= x,
            ).length;
            return said === 0
              ? [["// name 1: …", "com"]]
              : [[`// name ${said}: "${BOOK_START[said - 1]}"`, "com"]];
          },
          from: B.readAaron - 0.1,
        },
      ],
      status: () => <Pill>{n(run.book.names)} names</Pill>,
    },
  ],
  [
    B.watch,
    {
      // Moose: open in the middle, keep the half the name is in.
      file: "moose.js · binary search",
      size: 30,
      rows: [
        {
          toks: [
            ["let", "kw"],
            [" lo = ", "plain"],
            ["0", "numlit"],
            [", hi = book.length - ", "plain"],
            ["1", "numlit"],
            [";", "plain"],
          ],
        },
        {
          toks: [
            ["while", "kw"],
            [" (lo <= hi) {", "plain"],
          ],
        },
        {
          toks: [
            ["  const", "kw"],
            [" mid = ", "plain"],
            ["Math", "fn"],
            [".floor((lo + hi) / ", "plain"],
            ["2", "numlit"],
            [");", "plain"],
          ],
        },
        {
          toks: [
            ["  if", "kw"],
            [" (book[mid] === name) ", "plain"],
            ["return", "kw"],
            [" mid;", "plain"],
          ],
        },
        {
          toks: [
            ["  if", "kw"],
            [" (book[mid] < name) lo = mid + ", "plain"],
            ["1", "numlit"],
            [";", "plain"],
          ],
        },
        {
          toks: [
            ["  else", "kw"],
            [" hi = mid - ", "plain"],
            ["1", "numlit"],
            [";", "plain"],
          ],
        },
        { toks: [["}", "plain"]] },
        {
          toks: (t) => {
            const k = lookAt(t);
            if (k === 0) return [["// look at the middle", "com"]];
            const s = STEPS[k - 1];
            if (s.kept === "found")
              return [[`// look ${k}: "${s.name}", found`, "accent"]];
            return [
              [
                `// look ${k}: "${s.name}", keep ${s.kept === "after" ? "after" : "before"}`,
                "com",
              ],
            ];
          },
          from: LOOKS[0] - 0.05,
        },
      ],
      hot: [
        [4, LOOKS[0], B.useless + 0.4],
        [4, after1 - 0.1, after3 + 0.4],
        [3, LOOKS[19] - 0.05, cut(10)],
      ],
      status: (t) => {
        const k = lookAt(t);
        if (k >= 20) return <Pill hot>found in {BINARY} looks</Pill>;
        if (k === 0) return <Pill>{n(run.book.names)} left</Pill>;
        const left = STEPS[k]?.left ?? 1;
        return (
          <Pill>
            look {k} · {n(left)} left
          </Pill>
        );
      },
    },
  ],
  [
    cut(10),
    {
      // The two of them on the same name, measured.
      file: `"${TARGET}" · ${n(run.book.names)} names`,
      rows: [
        { toks: [["// reading every name", "com"]] },
        {
          toks: [
            [`${n(LINEAR).padStart(7)}`, "accent"],
            [" looks  ", "plain"],
            [usText(MS.linearTarget), "dim"],
          ],
        },
        { toks: [["// binary search", "com"]], from: B.binary - 0.1 },
        {
          toks: [
            [`${n(BINARY).padStart(7)}`, "accent"],
            [" looks  ", "plain"],
            [usText(MS.binaryTarget), "dim"],
          ],
          from: B.binary - 0.1,
        },
      ],
      status: (t) =>
        t >= B.binary ? (
          <Pill hot>
            {n(LINEAR)} vs {BINARY}
          </Pill>
        ) : (
          <Pill>looks</Pill>
        ),
      footer: () =>
        `${run.machine.cpu} · Node ${run.machine.node.replace("v", "")} · median of ${MS.runs} runs`,
    },
  ],
  [
    cut(13),
    {
      // The catch: it only works on sorted data, which is what an index keeps.
      file: "the database version",
      size: 30,
      rows: [
        { toks: [["-- binary search needs the names sorted", "com"]] },
        {
          toks: [
            ["CREATE INDEX", "kw"],
            [" ON book (name);", "plain"],
          ],
          from: B.index - 0.1,
        },
        {
          toks: [["-- a sorted copy of every name", "com"]],
          from: B.copy - 0.1,
        },
        {
          toks: [
            ["SELECT", "kw"],
            [" phone ", "plain"],
            ["FROM", "kw"],
            [" book", "plain"],
          ],
          from: B.query - 0.1,
        },
        {
          toks: [
            ["WHERE", "kw"],
            [" name = ", "plain"],
            [`'${TARGET}'`, "str"],
            [";", "plain"],
          ],
          from: B.query - 0.1,
        },
      ],
      status: (t) =>
        t >= B.sorted ? (
          <Pill hot>needs sorted data</Pill>
        ) : (
          <Pill>the catch</Pill>
        ),
    },
  ],
  [
    cut(14),
    {
      // The next customer: the first name in the book.
      file: `"${FIRST}" · the first name`,
      rows: [
        { toks: [["// reading every name", "com"]] },
        {
          toks: [
            [`${String(FIRST_LINEAR).padStart(3)}`, "accent"],
            [" look", "plain"],
          ],
        },
        { toks: [["// binary search", "com"]] },
        {
          toks: [
            [`${String(FIRST_BINARY).padStart(3)}`, "plain"],
            [" looks", "plain"],
          ],
        },
      ],
      status: (t) =>
        t >= B.one ? (
          <Pill hot>the loop wins this one</Pill>
        ) : (
          <Pill>looks</Pill>
        ),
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
  lineFor(pane) * Math.max(1, shownRows(pane, t).length) +
  (pane.footer?.(t) ? FOOTER : 0);

const Card: React.FC<{ t: number; dy?: number }> = ({ t, dy = 0 }) => {
  const pane = paneAt(t);
  const visible = shownRows(pane, t);
  const size = pane.size ?? 36;
  const foot = pane.footer?.(t);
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
      <div style={{ paddingTop: PAD }}>
        {visible.map((row, i) => {
          const lit = (pane.hot ?? []).some(
            ([r, a, b]) => r === i && t >= a && t < b,
          );
          const toks = typeof row.toks === "function" ? row.toks(t) : row.toks;
          return (
            <div
              key={i}
              style={{
                position: "relative",
                height: lineFor(pane),
                display: "flex",
                alignItems: "center",
                ...MONO,
                fontSize: size,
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
                  width: GUTTER - 8,
                  textAlign: "right",
                  color: C.num,
                  fontSize: 24,
                }}
              >
                {i + 1}
              </span>
              <span style={{ width: 22 }} />
              {toks.map(([text, k], j) => (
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
      {foot && (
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
          }}
        >
          {foot}
        </div>
      )}
    </div>
  );
};

// Subtitles --------------------------------------------------------------------------------------

export const PHRASES: string[] = [
  "Moose, a customer needs\nMary Walter's number,",
  "and I already started at the\nvery first name in the book!",
  "Bean, that phone book\nhas a million names in it.",
  "Then I'll read faster.",
  "Aaron Aaron, Aaron Adam,\nAaron Adlai…",
  "It's in alphabetical order. Watch.",
  "The middle says Lin,\nand Walter comes after Lin,",
  "so this whole half is useless.",
  "You just pushed half the\nphone book off the counter!",
  "Half a million names\nyou'll never read.",
  "Reiner, after.\nStarbuck, after. Toft, after.",
  "Stop throwing the book away,\nI'm still on the A's!",
  "Every look throws away\nhalf of what's left.",
  "A million, then 500,000,\nthen 250,000.",
  "Walter, Mary. 20 looks.",
  "I would have read 985,000\nnames before I got there.",
  "That's binary search.",
  "Halve what's left every time,",
  "and a million names\ntakes 20 looks.",
  "So it always wins?",
  "Only on sorted data.",
  "That's all a database index is,\na sorted copy,",
  "so your query can do this\ninstead of reading every row.",
  "Next customer wants\nAaron Aaron.",
  "That's the first name in the book.",
  "One look!\nBeat that with your 19!",
];
const LINES = buildLines(PHRASES, Wd, E(16));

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

// The opening: the picture and a headline, the card with Moose's first line ----------------------

const OPEN_END = cut(2);
const HEAD_OUT = [OPEN_END - 0.3, OPEN_END - 0.05] as const;
const CARD_IN = [OPEN_END - 0.2, OPEN_END + 0.2] as const;
const HEADLINE_BOTTOM = 440;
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
        textShadow: "0 4px 24px #000000A0",
      }}
    >
      Find one name in
      <br />
      <span style={{ color: ACCENT }}>{n(run.book.names)}</span>
    </div>
  );
};

export const PhoneBookReel: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const cardK = interpolate(t, [CARD_IN[0], CARD_IN[1]], [0, 1], {
    ...clampOpts,
    easing: (x: number) => x * x * (3 - 2 * x),
  });
  const dy = 60 * (1 - cardK);
  const cardBottom =
    HEADLINE_BOTTOM +
    (CARD_TOP + dy + cardHeight(paneAt(t), t) - HEADLINE_BOTTOM) * cardK;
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
        src={staticFile("vr88/film.mp4")}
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
          opacity: cardK,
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
      {cardK > 0 && (
        <div style={{ position: "absolute", inset: 0, opacity: cardK }}>
          <Card t={t} dy={dy} />
        </div>
      )}
      <OpeningHeadline t={t} />
      <Subtitle frame={f} />
      <Watermark />
      <Audio src={staticFile("vr88/voice.mp3")} volume={1.1} />
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </div>
  );
};

// Sound: the things on screen ----------------------------------------------------------------------

const at = (s: number) => Math.round(s * FPS);
// film.py's page flips: every 0.28 s from 0.05 until 0.6 s before the first shove.
const FLIPS = Array.from(
  { length: Math.floor((B.useless - 0.6) / 0.28) },
  (_, i) => 0.05 + 0.28 * i,
);
const SHOVES = [B.useless, after1, after2, after3, ...LOOKS.slice(4, 19)];

const CUES: Array<{
  at: number;
  name: string;
  gain?: number;
  playbackRate?: number;
}> = [
  // pages turning while Bean reads
  ...FLIPS.map((x, i) => ({
    at: at(x + 0.05),
    name: "plate-swish",
    gain: 0.1,
    playbackRate: 2.2 + 0.15 * (i % 3),
  })),
  // each half: the push, then the thump on the floor
  ...SHOVES.flatMap((x, i) => [
    {
      at: at(x),
      name: "plate-swish",
      gain: i < 4 ? 0.45 : 0.25,
      playbackRate: i < 4 ? 1.0 : 1.4,
    },
    {
      at: at(x + (i < 4 ? 0.62 : 0.45)),
      name:
        i < 4 ? "kenney/impactSoft_heavy_000" : "kenney/impactWood_light_001",
      gain: i < 4 ? 0.65 : 0.28,
      playbackRate: i < 4 ? 0.85 : 1.2,
    },
  ]),
  // the last page, found
  { at: at(LOOKS[19]), name: "kenney/tick_002", gain: 0.5, playbackRate: 0.9 },
  { at: at(LOOKS[19] + 0.05), name: "appear", gain: 0.35 },
  { at: at(B.one), name: "kenney/confirmation_001", gain: 0.4 },
];
export const _beats = { B, at, LOOKS };
