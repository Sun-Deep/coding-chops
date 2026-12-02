import { Audio, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import envelope from "../../../curriculum/vertical/76-between-dates/audio/envelope.json";
import run from "../../../curriculum/vertical/76-between-dates/runs/report-01.json";
import { Sfx } from "../../shared/primitives/Sfx";
import { VerticalShell } from "../../shared/vertical/VerticalShell";
import { FPS } from "../../shared/video/timing";
import { EMPHASIS, LINES, STEMS, VOICE_END } from "./lines";
import {
  B,
  Calendar,
  Clock,
  Head,
  INK,
  LastSecond,
  Morph,
  POST_MOVE,
  Query,
  RUN_1159,
  RUN_HALF,
  SWEEP,
  T,
  TO_CLOCK,
  TO_MONTH,
  TO_SECOND,
  Total,
} from "./Scene";

/**
 * VR76, our November report says Cyber Monday made $0. A voiced 2D cut in
 * Remotion, no Blender film. The picture is in `Scene.tsx`; this file lays it
 * out with the captions, Egg and Potato's faces, the voice and the sounds.
 */
export const END = STEMS[11].endS + 1.6;
export const REEL_DURATION = Math.round(END * FPS);

// Egg and Potato, flat, beside the captions ------------------------------------------

const Egg: React.FC<{ open: number; blink: number }> = ({ open, blink }) => (
  <svg width={112} height={140} viewBox="0 0 112 140">
    <path d="M56 6 C88 6 106 52 106 84 C106 116 84 134 56 134 C28 134 6 116 6 84 C6 52 24 6 56 6 Z" fill="#F4EEE3" />
    <ellipse cx={30} cy={96} rx={9} ry={5} fill="#FF8FA3" opacity={0.8} />
    <ellipse cx={82} cy={96} rx={9} ry={5} fill="#FF8FA3" opacity={0.8} />
    {[38, 74].map((x) => (
      <g key={x}>
        <ellipse cx={x} cy={78} rx={10} ry={12 * (1 - 0.9 * blink)} fill="#FFFFFF" stroke="#D9D2C6" strokeWidth={1} />
        <circle cx={x} cy={79} r={6.5 * (1 - 0.9 * blink)} fill="#3F6FA8" />
        <circle cx={x} cy={79} r={3.6 * (1 - 0.9 * blink)} fill="#07070B" />
        <circle cx={x - 2} cy={76} r={1.6} fill="#FFFFFF" opacity={1 - blink} />
        <path d={`M${x - 11} ${66} q11 -7 22 0`} stroke="#5B4030" strokeWidth={3} fill="none" strokeLinecap="round" />
      </g>
    ))}
    <ellipse cx={56} cy={106} rx={9} ry={2 + 11 * open} fill="#3A0F1A" />
    <path d="M70 18 q10 -8 16 2 q-8 4 -16 -2 Z M70 18 q-12 -6 -14 6 q8 0 14 -6 Z" fill="#E2557A" />
  </svg>
);

const Potato: React.FC<{ open: number; blink: number }> = ({ open, blink }) => (
  <svg width={124} height={128} viewBox="0 0 124 128">
    <path d="M60 14 C92 10 116 34 118 66 C120 100 96 122 62 122 C28 122 6 102 6 70 C6 38 28 18 60 14 Z" fill="#B88A55" />
    <circle cx={34} cy={40} r={3} fill="#8A6236" />
    <circle cx={96} cy={96} r={3} fill="#8A6236" />
    <circle cx={22} cy={88} r={2.5} fill="#8A6236" />
    <path d="M62 14 v-10" stroke="#7FA650" strokeWidth={3} />
    <ellipse cx={55} cy={4} rx={7} ry={3} fill="#8CC152" />
    <ellipse cx={69} cy={4} rx={7} ry={3} fill="#8CC152" />
    {[42, 82].map((x) => (
      <g key={x}>
        <ellipse cx={x} cy={64} rx={10} ry={11 * (1 - 0.9 * blink)} fill="#FFFFFF" />
        <circle cx={x} cy={65} r={6 * (1 - 0.9 * blink)} fill="#4A6B3A" />
        <circle cx={x} cy={65} r={3.3 * (1 - 0.9 * blink)} fill="#07070B" />
        <circle cx={x} cy={64} r={16} fill="none" stroke="#1A1410" strokeWidth={4} />
        <path d={`M${x - 12} ${42} q12 -6 24 0`} stroke="#3A2616" strokeWidth={5} fill="none" strokeLinecap="round" />
      </g>
    ))}
    <path d="M58 64 h8" stroke="#1A1410" strokeWidth={4} />
    <ellipse cx={62} cy={98} rx={9} ry={2 + 10 * open} fill="#3A0F1A" />
  </svg>
);

const blinkAt = (t: number, seed: number) => {
  const period = 3.4 + seed;
  const p = ((t + seed) % period) / 0.16;
  return p < 1 ? Math.sin(Math.PI * p) : 0;
};

const Captions: React.FC<{ frame: number }> = ({ frame }) => {
  const i = LINES.findIndex((l) => frame >= l.from && frame < l.to);
  if (i < 0) return null;
  const line = LINES[i];
  const t = frame / FPS;
  // The speaker of the line, by the stem its first word falls in.
  const stem = STEMS.find((x) => line.from / FPS >= x.startS - 0.3 && line.from / FPS < x.endS);
  const who = stem?.speaker === "potato" ? "potato" : "egg";
  const open = Math.min(1, (envelope as Record<string, number[]>)[who][frame] ?? 0);
  const big = EMPHASIS.has(i);
  const k = interpolate(frame, [line.from, line.from + 5, line.to - 5, line.to], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <div style={{ position: "absolute", left: 96, width: 834, bottom: 1920 - 1460, display: "flex", alignItems: "flex-end", gap: 22 }}>
      <div style={{ flex: "0 0 124px", display: "flex", justifyContent: "center" }}>
        {who === "egg" ? <Egg open={open} blink={blinkAt(t, 0.3)} /> : <Potato open={open} blink={blinkAt(t, 1.1)} />}
      </div>
      <div
        style={{
          opacity: k,
          whiteSpace: "pre-line",
          color: INK,
          paddingBottom: 6,
          ...(big
            ? { fontSize: 52, fontWeight: 800, letterSpacing: "-0.04em", lineHeight: 1.1 }
            : { fontSize: 38, fontWeight: 600, letterSpacing: "-0.012em", lineHeight: 1.3 }),
        }}
      >
        {line.text}
      </div>
    </div>
  );
};

// Sound ------------------------------------------------------------------------------

const at = (s: number) => Math.round(s * FPS);
const keys = ([a, b]: readonly [number, number]) =>
  Array.from({ length: Math.max(1, Math.floor((b - a) / 0.085)) }, (_, i) => ({
    at: at(a + i * 0.085),
    name: `kenney/click_00${2 + ((i * 3) % 4)}`,
    gain: 0.3,
  }));
/* One clink for every coin as the piles fill. */
const coinDrops = (from: number, count: number, step: number, gain: number) =>
  Array.from({ length: count }, (_, i) => ({ at: at(from + i * step), name: "coin-clink", gain: gain - 0.02 * (i % 3) }));
const CUES = [
  ...keys(T.edit),
  ...keys(T.rewrite),
  /* The coins land, day by day, then the two towers. */
  ...coinDrops(0.1, 10, 0.11, 0.24),
  { at: at(0.9), name: "kenney/impactWood_medium_001", gain: 0.45 },
  { at: at(1.2), name: "kenney/impactSoft_heavy_000", gain: 0.45 },
  { at: at(B.biggest), name: "kenney/impactBell_heavy_000", gain: 0.2 },
  { at: at(B.nov1 - 0.1), name: "kenney/tick_001", gain: 0.3 },
  { at: at(B.nov30 - 0.1), name: "kenney/tick_001", gain: 0.3 },
  { at: at(TO_CLOCK), name: "kenney/switch_004", gain: 0.4 },
  { at: at(B.after), name: "kenney/error_004", gain: 0.3 },
  { at: at(B.n4100 - 0.15), name: "kenney/impactSoft_heavy_000", gain: 0.45 },
  ...Array.from({ length: 12 }, (_, i) => ({ at: at(SWEEP + i * 0.115), name: "kenney/tick_001", gain: 0.25 })),
  { at: at(TO_SECOND), name: "kenney/switch_003", gain: 0.4 },
  ...Array.from({ length: 12 }, (_, i) => ({ at: at(TO_SECOND + 0.7 + 0.16 * i), name: "kenney/tick_002", gain: 0.32 })),
  { at: at(TO_MONTH), name: "kenney/switch_004", gain: 0.35 },
  { at: at(POST_MOVE), name: "kenney/impactWood_light_002", gain: 0.45 },
  { at: at(POST_MOVE + 0.7), name: "kenney/impactWood_medium_001", gain: 0.4 },
  { at: at(B.december - 0.1), name: "kenney/tick_001", gain: 0.35 },
  { at: at(RUN_HALF), name: "kenney/confirmation_001", gain: 0.45 },
  ...coinDrops(RUN_HALF + 0.05, 6, 0.12, 0.25),
  { at: at(B.good), name: "kenney/impactBell_heavy_000", gain: 0.3 },
];

export const BetweenDatesReel: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  return (
    <VerticalShell>
      <Head t={t} />
      <Query t={t} />
      <Calendar t={t} />
      <Morph t={t} />
      <Clock t={t} />
      <LastSecond t={t} />
      <Total t={t} />
      <Captions frame={frame} />
      <Sequence durationInFrames={VOICE_END + 10} layout="none">
        <Audio src={staticFile("vr76/voice.mp3")} volume={1.15} />
      </Sequence>
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </VerticalShell>
  );
};

/** Unused here; kept so the run's conditions travel with the cut. */
export const CONDITIONS = run.conditions;
export { RUN_1159, INK, interpolate };
