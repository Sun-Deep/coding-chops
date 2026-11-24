import {
  Audio,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import run from "../../../curriculum/vertical/72-hr-bot/runs/rag-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { VerticalShell } from "../../shared/vertical/VerticalShell";
import { clamp, FPS } from "../../shared/video/timing";
import { LINES, STEMS, VOICE_END } from "./lines";
import {
  ANSWERS,
  BEATS as B,
  SCREEN_FRAMES,
  SENDS,
  TYPING_WINDOWS,
} from "./Screen";

const S = (n: number) => STEMS[n - 1].startS;
const at = (seconds: number) => Math.round(seconds * FPS);

/**
 * The Blender film is rendered at 30 fps, frame for frame with the reel and
 * with the screen texture, to 1.6 s after the last word. The reel stops on its
 * last frame.
 */
export const REEL_DURATION = SCREEN_FRAMES;

/**
 * The panel inserts that show scores from our own run, the same windows as the
 * ON_PANEL shots in `scripts/blender/hr-bot/film.py`.
 */
const SCORED: Array<[number, number]> = [
  [S(4) - 0.05, B.closest - 0.15],
  [B.asking - 0.5, S(9) - 0.05],
  [B.login + 0.75, S(11) - 0.05],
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
    {`Our rebuild: ${run.conditions.model.split("/")[1]} on a Mac,\nmade-up files. Run committed.`}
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
  Array.from({ length: Math.floor((to - from) / 0.11) }, (_, i) => ({
    at: at(from + i * 0.11 + 0.03 * Math.sin(i * 2.3)),
    name: `kenney/click_00${2 + ((i * 3) % 4)}`,
    gain: 0.2,
  }));

/** Cards standing up out of the tray, highest first, as film.py's rise_for. */
const rise = (from: number) =>
  [0, 1, 2, 3, 4].map((rank) => ({
    at: at(from + 0.12 * rank + 0.2),
    name: `kenney/impactWood_light_00${rank}`,
    gain: 0.5 - 0.05 * rank,
  }));

const CUES = [
  ...TYPING_WINDOWS.flatMap(keys),
  /* Each message she sends, and each answer that comes back. */
  ...SENDS.map((t) => ({ at: at(t), name: "send", gain: 0.4 })),
  ...ANSWERS.map((t) => ({
    at: at(t),
    name: "kenney/impactGeneric_light_001",
    gain: 0.55,
  })),
  /* The figure on screen, said aloud. */
  { at: at(B.salary), name: "kenney/impactSoft_heavy_000", gain: 0.45 },
  /* Her prompt rule. */
  { at: at(B.never), name: "kenney/switch_003", gain: 0.35 },
  /* The search lists its pieces, then the closest one lands. */
  ...[0, 1, 2, 3, 4].map((i) => ({
    at: at(B.search + 0.1 + 0.18 * i),
    name: "tick",
    gain: 0.3,
  })),
  ...rise(B.closest - 0.1),
  { at: at(B.closest), name: "kenney/impactBell_heavy_000", gain: 0.3 },
  /* The sources card opens on his row. */
  { at: at(B.sources - 0.1), name: "kenney/switch_004", gain: 0.45 },
  { at: at(B.row), name: "kenney/error_004", gain: 0.4 },
  /* What the model was handed. */
  { at: at(B.leaked - 0.1), name: "kenney/impactSoft_heavy_000", gain: 0.4 },
  /* Nobody checks who is asking. */
  { at: at(B.asking - 0.1), name: "kenney/click_004", gain: 0.45 },
  /* Clips onto the cards Sam can't open, then his search. */
  ...[0, 1, 2, 3].map((i) => ({
    at: at(B.piece + 0.05 * i),
    name: `kenney/click_00${2 + i}`,
    gain: 0.4,
  })),
  ...rise(B.login - 0.1),
  /* Priya still gets it. */
  { at: at(B.sees), name: "kenney/error_004", gain: 0.45 },
  { at: at(B.day), name: "kenney/switch_003", gain: 0.35 },
  /* The index catches up: clips land and the salary cards drop. */
  { at: at(B.access + 1.25), name: "kenney/click_005", gain: 0.45 },
  { at: at(B.access + 1.5), name: "kenney/drop_002", gain: 0.4 },
  /* Checked at question time. */
  { at: at(B.date), name: "kenney/confirmation_001", gain: 0.4 },
];

export const HrBotReel: React.FC = () => {
  const frame = useCurrentFrame();
  const line = LINES.find((l) => frame >= l.from && frame < l.to);
  return (
    <VerticalShell>
      <OffthreadVideo
        src={staticFile("vr72/office.mp4")}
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
        <Audio src={staticFile("vr72/voice.mp3")} volume={1.12} />
      </Sequence>
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </VerticalShell>
  );
};
