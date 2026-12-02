import {
  Audio,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import run from "../../../curriculum/vertical/75-half-price/runs/sale-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { VerticalShell } from "../../shared/vertical/VerticalShell";
import { clamp, FPS } from "../../shared/video/timing";
import { LINES, STEMS, VOICE_END } from "./lines";
import {
  BEATS as B,
  ORDER_TIMES,
  RESTORE_AT,
  SALE_AT,
  SCREEN_FRAMES,
  SENDS,
  TYPING_WINDOWS,
} from "./Screen";
import { SCREEN_SHOTS, TAG_FLIPS } from "./shots";

const S = (n: number) => STEMS[n - 1].startS;
const at = (seconds: number) => Math.round(seconds * FPS);

/**
 * The Blender film is rendered at 30 fps, frame for frame with the reel and
 * with the screen texture, to 1.6 s after the last word.
 */
export const REEL_DURATION = SCREEN_FRAMES;

const Provenance: React.FC<{ frame: number; from: number }> = ({ frame, from }) => (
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
    {`Our run: Postgres ${run.conditions.postgres.split(" ")[0]} on a Mac,\nmade-up catalogue. Run committed.`}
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

/** Keys under her mitts while she types, the same windows film.py presses them in. */
const keys = ([from, to]: readonly [number, number]) =>
  Array.from({ length: Math.max(1, Math.floor((to - from) / 0.09)) }, (_, i) => ({
    at: at(from + i * 0.09 + 0.02 * Math.sin(i * 2.3)),
    name: `kenney/click_00${2 + ((i * 3) % 4)}`,
    gain: 0.22,
  }));

const CUES = [
  ...TYPING_WINDOWS.flatMap(keys),
  ...SENDS.map((t) => ({ at: at(t), name: "kenney/click_004", gain: 0.4 })),
  /* UPDATE 2250. */
  { at: at(B.result), name: "kenney/impactSoft_heavy_000", gain: 0.5 },
  /* Every tag on the shelf flips, one soft wooden tap a tag. */
  ...TAG_FLIPS.map((f, i) => ({
    at: at(f.at),
    name: `kenney/impactWood_light_00${i % 5}`,
    gain: 0.16 + 0.04 * (i % 3),
  })),
  /* The brackets Postgres reads. */
  { at: at(B.so4 - 0.1), name: "kenney/switch_004", gain: 0.4 },
  { at: at(B.add - 0.05), name: "kenney/switch_003", gain: 0.3 },
  /* The printer prints a receipt for every half-price order. */
  ...ORDER_TIMES.flatMap((t) =>
    [0, 0.05, 0.1, 0.15].map((d, j) => ({ at: at(t + d), name: "kenney/tick_002", gain: 0.1 + 0.02 * j })),
  ),
  /* Running it again: $32.50. */
  { at: at(B.halves - 0.05), name: "kenney/impactSoft_heavy_000", gain: 0.4 },
  /* The prices come back, then the sale lands on Nike only. */
  { at: at(RESTORE_AT), name: "kenney/confirmation_001", gain: 0.3 },
  { at: at(SALE_AT), name: "kenney/impactBell_heavy_000", gain: 0.3 },
  /* What the orders cost. */
  { at: at(B.losing - 0.1), name: "coin-clink", gain: 0.35 },
  { at: at(B.brackets12 - 0.1), name: "kenney/confirmation_001", gain: 0.3 },
];

export const HalfPriceReel: React.FC = () => {
  const frame = useCurrentFrame();
  const line = LINES.find((l) => frame >= l.from && frame < l.to);
  return (
    <VerticalShell>
      <OffthreadVideo
        src={staticFile("vr75/kitchen.mp4")}
        muted
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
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
      {SCREEN_SHOTS.filter(([a, b]) => frame >= at(a) && frame < at(b)).map(([a]) => (
        <Provenance key={a} frame={frame} from={a} />
      ))}
      {line ? <Line text={line.text} first={line.from === 0} /> : null}
      <Sequence durationInFrames={VOICE_END + 10} layout="none">
        <Audio src={staticFile("vr75/voice.mp3")} volume={1.12} />
      </Sequence>
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </VerticalShell>
  );
};

export { S };
