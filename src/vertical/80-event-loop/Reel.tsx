import { Audio, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import envelope from "../../../curriculum/vertical/80-event-loop/audio/envelope.json";
import { Sfx } from "../../shared/primitives/Sfx";
import { VerticalShell } from "../../shared/vertical/VerticalShell";
import { FPS } from "../../shared/video/timing";
import { EMPHASIS, LINES, ROWS, VOICE_END } from "./lines";
import { B, Board, CHIP_TIMES, END, FLOOD_TICKS, FREEZE_LEN, Head, INK, PRINT_TIMES, TURN_TIMES } from "./Scene";

/**
 * VR80, the event loop interview: Potato shows three snippets, Egg says what
 * they print. A voiced 2D cut in Remotion, played along with: before each
 * answer the video stops and counts down. The picture is in `Scene.tsx`; this
 * file lays it out with the captions, the two faces, the voice and the sounds.
 */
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
  // The speaker of the line, by the row its first word falls in.
  const row = ROWS.find((x) => line.from / FPS >= x.startS - 0.3 && line.from / FPS < x.endS);
  const who = row?.speaker === "potato" ? "potato" : "egg";
  const open = Math.min(1, (envelope as Record<string, number[]>)[who][frame] ?? 0);
  const big = EMPHASIS.has(i);
  const k = interpolate(frame, [line.from, line.from + 5, line.to - 5, line.to], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <div style={{ position: "absolute", left: 96, width: 834, bottom: 1920 - 1460, display: "flex", alignItems: "flex-end", gap: 22 }}>
      <div style={{ flex: "0 0 124px", display: "flex", justifyContent: "center", opacity: Math.max(k, 0.0) }}>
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

const at = (s: number) => Math.max(0, Math.round(s * FPS));
const CUES = [
  { at: at(0.05), name: "kenney/switch_004", gain: 0.3 },
  ...[B.r2 - 0.3, B.last10].map((s) => ({ at: at(s), name: "kenney/switch_003", gain: 0.35 })),
  { at: at(B.zero6 - 0.1), name: "kenney/switch_003", gain: 0.3 },
  { at: at(B.verdict - 0.1), name: "kenney/switch_003", gain: 0.35 },
  // The stops: a switch, a tick a second, a bell when the answer lands, a thud for a wrong pick.
  ...TURN_TIMES.flatMap((x) => [
    { at: at(x.at), name: "kenney/switch_004", gain: 0.4 },
    ...[0, 1, 2].map((c) => ({ at: at(x.at + 0.1 + c * ((FREEZE_LEN - 0.3) / 3)), name: "kenney/tick_002", gain: 0.45 })),
    { at: at(x.reveal), name: "kenney/confirmation_001", gain: 0.3 },
  ]),
  { at: at(B.eggA), name: "kenney/click_002", gain: 0.35 },
  // Each callback into its queue, and each print.
  ...CHIP_TIMES.map((c) => ({ at: at(c), name: "kenney/impactWood_light_001", gain: 0.35 })),
  ...PRINT_TIMES.map((p) => ({ at: at(p), name: "kenney/click_003", gain: 0.4 })),
  { at: at(B.b3 + 0.3), name: "kenney/error_004", gain: 0.35 },
  { at: at(B.right10), name: "kenney/confirmation_001", gain: 0.35 },
  { at: at(B.millisecond7 - 0.3), name: "kenney/impactWood_light_002", gain: 0.4 },
  // Round 3: the microtask coming back, faster and faster, then the timer finally runs.
  ...FLOOD_TICKS.map((s) => ({ at: at(s), name: "kenney/tick_001", gain: 0.18 })),
  { at: at(B.ms11 + 0.45), name: "kenney/impactSoft_heavy_000", gain: 0.5 },
  { at: at(B.queues12), name: "kenney/impactBell_heavy_000", gain: 0.25 },
];

export const EventLoopReel: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  return (
    <VerticalShell>
      <Head t={t} />
      <Board t={t} />
      <Captions frame={frame} />
      <Sequence durationInFrames={VOICE_END + 10} layout="none">
        <Audio src={staticFile("vr80/voice.mp3")} volume={1.15} />
      </Sequence>
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </VerticalShell>
  );
};
