import {
  Audio,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import run from "../../../curriculum/vertical/73-banned-orders/runs/subquery-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { VerticalShell } from "../../shared/vertical/VerticalShell";
import { clamp, FPS } from "../../shared/video/timing";
import { LINES, STEMS, VOICE_END } from "./lines";
import {
  BEATS as B,
  DELETE_240_AT,
  ROLLBACK_AT,
  SCREEN_END,
  SCREEN_FRAMES,
  SENDS,
  TYPING_WINDOWS,
} from "./Screen";

const S = (n: number) => STEMS[n - 1].startS;
const E = (n: number) => STEMS[n - 1].endS;
const at = (seconds: number) => Math.round(seconds * FPS);

/**
 * The Blender film is rendered at 30 fps, frame for frame with the reel and
 * with the screen texture, to 1.6 s after the last word.
 */
export const REEL_DURATION = SCREEN_FRAMES;

/**
 * The screen inserts that show our own Postgres run, the same windows as the
 * pane shots in `scripts/blender/banned-orders/film.py`.
 */
const SCORED: Array<[number, number]> = [
  [B.table - 0.25, S(6) - 0.05],
  [B.plan - 0.1, S(7) - 0.05],
  [B.nightly + 0.3, S(8) - 0.05],
  [B.march + 0.5, B.tonight - 0.1],
  [ROLLBACK_AT + 1.2, S(12) - 0.05],
  [B.same - 0.1, DELETE_240_AT + 0.6],
  [B.fails - 0.4, SCREEN_END - 1.2],
];

const Provenance: React.FC<{ frame: number; from: number }> = ({
  frame,
  from,
}) => (
  <div
    style={{
      position: "absolute",
      top: 190,
      right: 96,
      textAlign: "right",
      whiteSpace: "pre-line",
      opacity: interpolate(frame, [at(from) + 3, at(from) + 15], [0, 1], clamp),
      fontFamily: theme.monoFamily,
      fontSize: 21,
      lineHeight: 1.35,
      color: "#F8F5EA",
      textShadow: "0 1px 8px rgba(0,0,0,.9)",
    }}
  >
    {`Our run: Postgres ${run.conditions.postgres.split(" ")[0]} on a Mac,\nmade-up tables, rolled back. Run committed.`}
  </div>
);

const Line: React.FC<{ text: string; first: boolean }> = ({ text, first }) => (
  <div
    style={{
      position: "absolute",
      top: 272,
      left: 96,
      width: 888,
      display: "flex",
      justifyContent: "center",
    }}
  >
    <div
      style={{
        padding: "12px 26px 14px",
        borderRadius: 24,
        background: "rgba(16, 11, 26, 0.74)",
        textAlign: "center",
        whiteSpace: "pre-line",
        color: "#F8F5EA",
        fontWeight: 800,
        fontSize: first ? 60 : 58,
        lineHeight: 1.1,
        letterSpacing: "-0.03em",
      }}
    >
      {text}
    </div>
  </div>
);

/** Keys under her paws while she types, the same windows film.py presses them in. */
const keys = ([from, to]: readonly [number, number]) =>
  Array.from(
    { length: Math.max(1, Math.floor((to - from) / 0.11)) },
    (_, i) => ({
      at: at(from + i * 0.11 + 0.03 * Math.sin(i * 2.3)),
      name: `kenney/click_00${2 + ((i * 3) % 4)}`,
      gain: 0.2,
    }),
  );

/** Paper slips toppling or standing, one tap per few slips, left to right. */
const slips = (from: number, step: number, count: number, gain: number) =>
  Array.from({ length: count }, (_, i) => ({
    at: at(from + step * i),
    name: `kenney/impactWood_light_00${i % 5}`,
    gain: gain - 0.03 * (i % 3),
  }));

const CUES = [
  ...TYPING_WINDOWS.flatMap(keys),
  ...SENDS.map((t) => ({ at: at(t), name: "send", gain: 0.35 })),
  /* DELETE 1000000, and every slip on the desk goes over. */
  { at: at(B.result), name: "kenney/impactSoft_heavy_000", gain: 0.55 },
  ...slips(B.result + 0.12, 0.075, 6, 0.42),
  /* The column it doesn't have, and the one it borrowed. */
  { at: at(B.column - 0.15), name: "kenney/switch_003", gain: 0.35 },
  { at: at(B.borrows - 0.05), name: "kenney/switch_004", gain: 0.4 },
  /* Every order, true. */
  ...[0, 1, 2].map((i) => ({
    at: at(S(5) + 0.45 + 0.45 * i),
    name: "tick",
    gain: 0.3,
  })),
  { at: at(B.itself - 0.2), name: "kenney/impactSoft_heavy_000", gain: 0.35 },
  /* The plan says where user_id comes from. */
  { at: at(B.reading - 0.1), name: "kenney/impactBell_heavy_000", gain: 0.3 },
  /* The nightly job, with no BEGIN. */
  { at: at(B.two - 0.1), name: "kenney/error_004", gain: 0.4 },
  ...[0, 1, 2, 3, 4, 5, 6].map((i) => ({
    at: at(B.march - 0.5 + 0.08 * i),
    name: "kenney/tick_001",
    gain: 0.25,
  })),
  { at: at(B.tonight - 0.15), name: "kenney/impactSoft_heavy_000", gain: 0.45 },
  /* ROLLBACK: the slips stand back up. */
  ...slips(ROLLBACK_AT + 0.05, 0.065, 5, 0.32),
  /* The aliased line fails, and the hint offers the same mistake. */
  { at: at(E(10) + 0.05), name: "kenney/error_004", gain: 0.3 },
  { at: at(B.ouser - 0.1), name: "kenney/switch_003", gain: 0.35 },
  { at: at(B.same + 0.1), name: "kenney/impactSoft_heavy_000", gain: 0.4 },
  /* DELETE 240 is read in the pane, then the two stamped slips fall (film.py's T_STAMP). */
  ...[0, 1].map((j) => ({
    at: at(DELETE_240_AT + 0.75 + 0.08 * j + 0.18),
    name: `kenney/impactWood_light_00${j + 1}`,
    gain: 0.45,
  })),
  { at: at(B.committed - 0.05), name: "kenney/confirmation_001", gain: 0.4 },
  /* The subquery on its own fails, which is how you catch it. */
  { at: at(B.fails - 0.15), name: "kenney/error_004", gain: 0.4 },
];

export const BannedOrdersReel: React.FC = () => {
  const frame = useCurrentFrame();
  const line = LINES.find((l) => frame >= l.from && frame < l.to);
  return (
    <VerticalShell>
      <OffthreadVideo
        src={staticFile("vr73/office.mp4")}
        muted
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          objectFit: "cover",
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: "0 0 auto 0",
          height: 360,
          background:
            "linear-gradient(180deg, rgba(0,0,0,.58) 0%, rgba(0,0,0,.34) 60%, rgba(0,0,0,0) 100%)",
        }}
      />
      {SCORED.filter(([a, b]) => frame >= at(a) && frame < at(b)).map(([a]) => (
        <Provenance key={a} frame={frame} from={a} />
      ))}
      {line ? <Line text={line.text} first={line.from === 0} /> : null}
      <Sequence durationInFrames={VOICE_END + 10} layout="none">
        <Audio src={staticFile("vr73/voice.mp3")} volume={1.12} />
      </Sequence>
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </VerticalShell>
  );
};
