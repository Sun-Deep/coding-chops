import type { CSSProperties, ReactNode } from "react";
import {
  Audio,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import words from "../../../curriculum/vertical/89-one-space/audio/captions/edit.json";
import rows from "../../../curriculum/vertical/89-one-space/audio/edit-map.json";
import run from "../../../curriculum/vertical/89-one-space/runs/exfat-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { buildLines } from "../../shared/vertical/EggPotatoCaptions";
import { LEFT, RIGHT } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Watermark } from "../../shared/vertical/Watermark";
import { FPS } from "../../shared/video/timing";

/**
 * VR89, one space in an rm command. Moose and Bean in a storeroom whose wall
 * is the disk (`scripts/blender/one-space/film.py`, encoded to
 * public/vr89/film.mp4), under a terminal card.
 *
 * Frame 0 has the command at its largest with the stray space filled in
 * orange, under the headline, while every label falls off the wall. The card
 * then follows the talk: what the shell hands to rm with and without the
 * space, what -f means, names against data, the download eating the files,
 * which disks can be read back, the echo habit, and what git still has. Every
 * count is from `runs/exfat-01.json`.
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
export const REEL_END = E(19) + 1.4;
export const REEL_FRAMES = Math.floor(REEL_END * FPS);

const GROUND = "#0B0B0D";
const MONO: CSSProperties = {
  fontFamily: theme.monoFamily,
  fontVariantLigatures: "none",
  fontFeatureSettings: '"liga" 0, "calt" 0',
};
const SANS: CSSProperties = { fontFamily: theme.fontFamily };
// Terminal colours in VR88's editor set: command, flags, paths, comments.
const C = {
  plain: "#E4E4EA",
  cmd: "#82AAFF",
  flag: "#C792EA",
  path: "#C3E88D",
  com: "#7E879A",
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

// The run ------------------------------------------------------------------------------------------
const FILES = run.files;
const LEFT_AFTER_4MB = run.curve[1].readable;
const LOST = run.overwritten.length;
if (
  FILES !== 812 ||
  run.filesAfter !== 0 ||
  run.stillOnDisk !== 812 ||
  run.curve[1].savedMB !== 4 ||
  LEFT_AFTER_4MB !== 537 ||
  LOST !== 275 ||
  run.meant !== "rm -rf access.log debug.log error.log" ||
  run.typed !== "rm -rf access.log debug.log docs error.log scripts src .log" ||
  run.echo.prints !== run.typed ||
  run.echo.leftAfter !== 6 ||
  run.git.afterRm.join() !== ".git" ||
  run.git.afterRestore !== run.git.committed
)
  throw new Error("the run changed: check the script and the card");

// Beats, from the take, the same as film.py ------------------------------------------------------
const cut = (k: number) => S(k) - 0.12;
const B = {
  space: W("space", S(2)),
  star: W("star", S(4)),
  everything: W("everything", S(4)),
  dotlog: W("dot", S(4)),
  flag: W("f", S(6)),
  dont: W("dont", S(6)),
  names: W("names", S(8)),
  label: W("label", S(8)),
  data: W("data", S(8)),
  dl: W("downloading", S(9)),
  n275: W("275", S(12)),
  stop: W("stop", S(12)),
  out: W("out", S(12)),
  usb: W("usb", S(14)),
  ssd: W("ssd", S(14)),
  wipe: W("wipe", S(14)),
  echo: W("echo", S(16)),
  shows: W("shows", S(16)),
  nothing: W("nothing", S(16)),
  push: W("push", S(18)),
};
// film.py's video_kb: how much of the 4 MB download has been saved.
const ease = (t: number, a: number, b: number) => {
  const p = Math.max(0, Math.min(1, (t - a) / (b - a)));
  return p * p * (3 - 2 * p);
};
const KB: Array<[number, number]> = [
  [B.dl, 0],
  [S(10), 420],
  [S(11) - 0.1, 2600],
  [B.n275 + 0.5, 4096],
];
const savedKB = (t: number) => {
  if (t <= KB[0][0]) return 0;
  for (let i = 1; i < KB.length; i++)
    if (t < KB[i][0])
      return (
        KB[i - 1][1] +
        (KB[i][1] - KB[i - 1][1]) * ease(t, KB[i - 1][0], KB[i][0])
      );
  return 4096;
};
const lostAt = (t: number) =>
  t < B.dl
    ? 0
    : run.overwritten.filter(
        (o) => savedKB(t) >= o.atKB + 8 || savedKB(t) >= 4096,
      ).length;

type Kind = keyof typeof C | "accent" | "gap";
type Tok = [string, Kind];
type Pane = {
  file: string;
  size?: number;
  rows: Array<{ toks: Tok[] | ((t: number) => Tok[]); from?: number }>;
  hot?: Array<[number, number, number]>; // row, from, to
  status: (t: number) => ReactNode;
  footer?: (t: number) => string | null;
  bar?: (t: number) => number;
};
const lineFor = (p: Pane) =>
  (p.size ?? 36) >= 60 ? 108 : (p.size ?? 36) >= 34 ? 54 : 46;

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

// The command, with the stray space as its own lit block.
const typed = (): Tok[] => [
  ["rm ", "cmd"],
  ["-rf ", "flag"],
  ["*", "path"],
  [" ", "gap"],
  [".log", "path"],
];

const PANES: Array<[number, Pane]> = [
  [
    0,
    {
      file: "~/shop",
      size: 96,
      rows: [{ toks: typed() }],
      status: () => <Pill hot>{FILES} files deleted</Pill>,
    },
  ],
  [
    cut(4),
    {
      // The shell fills in the star before rm starts.
      file: "what rm was told to delete",
      size: 30,
      rows: [
        {
          toks: [
            ["rm ", "cmd"],
            ["-rf ", "flag"],
            ["*.log", "path"],
            ["     # what Bean meant", "com"],
          ],
        },
        { toks: [["  access.log debug.log error.log", "dim"]] },
        {
          toks: [
            ["rm ", "cmd"],
            ["-rf ", "flag"],
            ["*", "path"],
            [" ", "gap"],
            [".log", "path"],
            ["    # what Bean typed", "com"],
          ],
        },
        {
          toks: [
            ["  access.log debug.log ", "dim"],
            ["docs", "accent"],
            [" error.log", "dim"],
          ],
          from: B.star,
        },
        {
          toks: [["  scripts src", "accent"]],
          from: B.star,
        },
        {
          toks: [
            ["  .log", "plain"],
            ["              # no such file", "com"],
          ],
          from: B.dotlog,
        },
      ],
      hot: [
        [3, B.star, cut(5)],
        [4, B.star, cut(5)],
      ],
      status: (t) =>
        t >= B.everything ? (
          <Pill hot>* is everything here</Pill>
        ) : (
          <Pill>one space apart</Pill>
        ),
    },
  ],
  [
    cut(5),
    {
      file: "~/shop",
      rows: [
        { toks: typed() },
        {
          toks: [
            ["-r", "flag"],
            ["  folders and all inside", "dim"],
          ],
          from: B.flag - 0.1,
        },
        {
          toks: (t) => [
            ["-f", t >= B.dont ? "accent" : "flag"],
            ["  never ask first", t >= B.dont ? "plain" : "dim"],
          ],
          from: B.flag - 0.1,
        },
      ],
      hot: [[2, B.dont, cut(7)]],
      status: () => <Pill>no questions asked</Pill>,
    },
  ],
  [
    cut(7),
    {
      file: "~/shop after rm",
      rows: [
        {
          toks: [
            ["names in the folder ", "dim"],
            [String(run.filesAfter).padStart(6), "plain"],
          ],
        },
        {
          toks: [
            ["files still on disk ", "dim"],
            [String(run.stillOnDisk).padStart(6), "accent"],
          ],
          from: B.data - 0.05,
        },
      ],
      hot: [[1, B.data, cut(9)]],
      status: (t) =>
        t >= B.data ? (
          <Pill hot>
            {run.stillOnDisk} of {FILES}
          </Pill>
        ) : (
          <Pill>the names are gone</Pill>
        ),
      footer: (t) =>
        t >= B.data ? "every byte read back from the raw disk" : null,
    },
  ],
  [
    cut(9),
    {
      // The download, and what it is landing on.
      file: "saving cat-video.mp4",
      rows: [
        {
          toks: (t) => [
            ["saved          ", "dim"],
            [`${(savedKB(t) / 1024).toFixed(1)} of 4.0 MB`, "plain"],
          ],
        },
        {
          toks: (t) => [
            ["still readable ", "dim"],
            [`${FILES - lostAt(t)} files`, lostAt(t) > 0 ? "accent" : "plain"],
          ],
        },
      ],
      hot: [[1, S(10), cut(14)]],
      status: (t) =>
        t >= B.out + 0.1 ? (
          <Pill>drive pulled out</Pill>
        ) : lostAt(t) > 0 ? (
          <Pill hot>{lostAt(t)} files overwritten</Pill>
        ) : (
          <Pill>downloading</Pill>
        ),
      bar: (t) => savedKB(t) / 4096,
    },
  ],
  [
    cut(14),
    {
      file: "can you get them back?",
      size: 32,
      rows: [
        { toks: [["USB drive", "plain"]] },
        {
          toks: [
            ["  a recovery tool can read ", "dim"],
            [`${LEFT_AFTER_4MB}`, "accent"],
            [" files", "dim"],
          ],
          from: B.usb,
        },
        { toks: [["laptop SSD", "plain"]], from: B.ssd - 0.3 },
        {
          toks: [["  the drive may already have wiped them", "dim"]],
          from: B.wipe,
        },
      ],
      status: (t) =>
        t >= B.ssd ? (
          <Pill hot>don't count on it</Pill>
        ) : (
          <Pill>it depends</Pill>
        ),
    },
  ],
  [
    cut(16),
    {
      // The habit: the shell still fills in the star, and echo only prints it.
      file: "~/shop",
      size: 34,
      rows: [
        {
          toks: (t) => [
            ["echo ", t >= B.echo ? "accent" : "plain"],
            ...typed(),
          ],
        },
        {
          toks: [
            ["rm -rf access.log debug.log ", "dim"],
            ["docs", "plain"],
          ],
          from: B.shows,
        },
        {
          toks: [
            ["error.log ", "dim"],
            ["scripts src", "plain"],
            [" .log", "dim"],
          ],
          from: B.shows,
        },
      ],
      hot: [[0, B.echo, B.shows]],
      status: (t) =>
        t >= B.nothing ? (
          <Pill hot>nothing deleted</Pill>
        ) : (
          <Pill>check first</Pill>
        ),
    },
  ],
  [
    cut(18),
    {
      // `*` skips names that start with a dot, so the repository outlives the mistake.
      file: "if you had committed",
      size: 32,
      rows: [
        { toks: [["# * skips names that start with a dot,", "com"]] },
        { toks: [["# so the .git folder is still there", "com"]] },
        {
          toks: [
            ["git ", "cmd"],
            ["restore ", "plain"],
            [".", "path"],
          ],
          from: B.push,
        },
        {
          toks: [["# every committed file comes back", "com"]],
          from: B.push + 0.3,
        },
      ],
      hot: [[2, B.push, REEL_END + 1]],
      status: () => <Pill hot>git still has it</Pill>,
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
const BAR = 34;
const cardHeight = (pane: Pane, t: number) =>
  HEAD +
  PAD * 2 +
  lineFor(pane) * Math.max(1, shownRows(pane, t).length) +
  (pane.footer?.(t) ? FOOTER : 0) +
  (pane.bar ? BAR : 0);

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
                  width: size >= 60 ? 22 : GUTTER - 8,
                  textAlign: "right",
                  color: C.num,
                  fontSize: 24,
                }}
              >
                {size >= 60 ? "" : i + 1}
              </span>
              <span style={{ width: 22 }} />
              {toks.map(([text, k], j) =>
                k === "gap" ? (
                  <span
                    key={j}
                    style={{
                      display: "inline-block",
                      height: size * 1.05,
                      borderRadius: size * 0.12,
                      background: ACCENT,
                    }}
                  >
                    {text}
                  </span>
                ) : (
                  <span
                    key={j}
                    style={{
                      color: k === "accent" ? ACCENT : C[k],
                      fontWeight: k === "accent" || size >= 60 ? 700 : 400,
                    }}
                  >
                    {text}
                  </span>
                ),
              )}
            </div>
          );
        })}
      </div>
      {pane.bar && (
        <div
          style={{
            position: "absolute",
            left: 24,
            right: 24,
            bottom: 22,
            height: 12,
            borderRadius: 6,
            background: "#1C2230",
            overflow: "hidden",
          }}
        >
          <div
            style={{
              width: `${100 * pane.bar(t)}%`,
              height: "100%",
              background: ACCENT,
            }}
          />
        </div>
      )}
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
  "Moose, I only wanted to\ndelete three log files,",
  "and now our whole\nproject is gone!",
  "You typed a space.",
  "Right there,\nbetween the star and the dot.",
  "It's one space!",
  "A star on its own means\neverything in this folder.",
  "So it deleted everything,",
  "and then it went looking\nfor a file called dot log.",
  "Why didn't it ask me\nif I was sure?",
  "Because you typed -f,\nand that means don't ask.",
  "So 812 files\nare just gone?",
  "Only their names.",
  "Delete takes the label off\nand calls the space free,",
  "but the data stays on the disk",
  "until something new lands on it.",
  "Oh good, because I'm downloading\na cat video to calm down.",
  "You're doing what?",
  "It's saving that right\non top of our files!",
  "It's only 4 megabytes!",
  "That was 275 files.",
  "Stop saving things\nand pull the drive out.",
  "Can we get the rest back?",
  "From this USB drive, yes,\nwith a recovery tool,",
  "but a laptop's SSD can wipe\ndeleted files by itself,",
  "so never count on it.",
  "Then how do I\nnever do this again?",
  "Put the word echo in front.",
  "It shows you exactly\nwhat you're about to delete",
  "and deletes nothing.",
  "That would have been nice\nto know this morning.",
  "So when did you\nlast push to git?",
  "What do you mean by last?",
];
const LINES = buildLines(PHRASES, Wd, E(19));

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

// The opening: a headline over the command, then the card moves up to its place -------------------

const OPEN_END = cut(2);
const HEAD_OUT = [OPEN_END - 0.3, OPEN_END - 0.05] as const;
const MOVE = [OPEN_END - 0.2, OPEN_END + 0.2] as const;
const OPEN_DY = 206;
const OpeningHeadline: React.FC<{ t: number }> = ({ t }) => {
  const k = interpolate(t, [HEAD_OUT[0], HEAD_OUT[1]], [1, 0], clampOpts);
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
        fontSize: 92,
        fontWeight: 800,
        letterSpacing: "-0.05em",
        lineHeight: 1.0,
        color: "#F2F2F4",
        opacity: k,
      }}
    >
      <span style={{ color: ACCENT }}>One space</span>
      <br />
      deleted everything
    </div>
  );
};

export const OneSpaceReel: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const dy = OPEN_DY * (1 - ease(t, MOVE[0], MOVE[1]));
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
        src={staticFile("vr89/film.mp4")}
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
      <Audio src={staticFile("vr89/voice.mp3")} volume={1.1} />
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </div>
  );
};

// Sound: the things on screen ----------------------------------------------------------------------

const at = (s: number) => Math.round(s * FPS);
type Cue = { at: number; name: string; gain?: number; playbackRate?: number };
// One knock for every eighth file the download takes, so the pace is heard.
const KNOCKS: number[] = [];
for (let f = at(B.dl), last = 0; f <= at(B.n275 + 0.6); f++) {
  const now = lostAt(f / FPS);
  if (now - last >= 8) {
    KNOCKS.push(f);
    last = now;
  }
}
const CUES: Cue[] = [
  // the labels coming off, thick at first and thinning out
  ...Array.from({ length: 15 }, (_, i) => ({
    at: at(0.02 + 0.21 * i),
    name: "plate-swish",
    gain: 0.26 - 0.012 * i,
    playbackRate: 1.9 + 0.18 * (i % 4),
  })),
  // the paw on the space bar
  { at: at(B.space), name: "kenney/click_004", gain: 0.6, playbackRate: 0.8 },
  {
    at: at(W("star", S(2))),
    name: "kenney/click_002",
    gain: 0.4,
    playbackRate: 0.9,
  },
  {
    at: at(W("dot", S(2))),
    name: "kenney/click_002",
    gain: 0.4,
    playbackRate: 0.9,
  },
  { at: at(B.star), name: "kenney/tick_002", gain: 0.35 },
  { at: at(B.dont), name: "kenney/tick_002", gain: 0.35 },
  // the label peeling off, then all the others
  { at: at(B.label + 0.15), name: "plate-swish", gain: 0.4, playbackRate: 1.5 },
  ...Array.from({ length: 7 }, (_, i) => ({
    at: at(B.label + 0.62 + 0.33 * i),
    name: "plate-swish",
    gain: 0.16,
    playbackRate: 1.9 + 0.2 * (i % 3),
  })),
  { at: at(B.data + 0.05), name: "appear", gain: 0.4 },
  // boxes pushed home
  ...KNOCKS.map((x, i) => ({
    at: x,
    name: `kenney/impactWood_light_00${i % 5}`,
    gain: 0.34,
    playbackRate: 1.15 + 0.08 * (i % 3),
  })),
  { at: at(B.n275), name: "kenney/error_004", gain: 0.35 },
  // the swipe, and the drive hitting the floor
  { at: at(B.out - 0.08), name: "plate-swish", gain: 0.55, playbackRate: 1.1 },
  { at: at(B.out), name: "kenney/switch_004", gain: 0.6 },
  {
    at: at(B.out + 0.62),
    name: "kenney/drop_002",
    gain: 0.5,
    playbackRate: 0.9,
  },
  { at: at(B.shows), name: "kenney/tick_001", gain: 0.4 },
  { at: at(B.nothing), name: "kenney/confirmation_001", gain: 0.35 },
];
export const _beats = { B, at, KNOCKS, lostAt };
