import { Audio, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import envelope from "../../../curriculum/vertical/79-lru-cache/audio/envelope.json";
import { Sfx } from "../../shared/primitives/Sfx";
import { VerticalShell } from "../../shared/vertical/VerticalShell";
import { FPS } from "../../shared/video/timing";
import { EMPHASIS, LINES, ROWS, VOICE_END } from "./lines";
import { B, Board, END, FREEZE_LEN, Head, INK, NEEDLE_MOVES, SCENES, TURN_TIMES } from "./Scene";
import paced from "./paced.json";
import { STEP } from "./typing";

/**
 * VR79, the LRU cache interview: Egg interviews, Potato codes. A voiced 2D cut
 * in Remotion, built to be played along with: three times the video stops and
 * counts down before the answer. The picture is in `Scene.tsx`; this file lays
 * it out with the captions, the two faces, the voice, the keys and the sounds.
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
const RUN1 = paced.runs[0].at;
const RUN2 = paced.runs[1].at;
const CUES = [
  { at: at(0.05), name: "kenney/error_004", gain: 0.4 },
  { at: at(B.rewind), name: "kenney/switch_004", gain: 0.4 },
  ...[SCENES.rule[0], SCENES.mapIdea[0], SCENES.editor1[0], SCENES.test1[0], SCENES.editor2[0], SCENES.test2[0], SCENES.cost[0], SCENES.list[0], SCENES.verdict[0]].map(
    (s) => ({ at: at(s), name: "kenney/switch_003", gain: 0.3 }),
  ),
  { at: at(B.constant - 0.1), name: "kenney/impactWood_light_002", gain: 0.45 },
  { at: at(B.throw + 0.2), name: "kenney/impactSoft_heavy_000", gain: 0.4 },
  { at: at(B.newest3 - 0.2), name: "kenney/click_004", gain: 0.4 },
  ...[0, 0.45, 0.9].map((d, i) => ({ at: at(B.order4 - 0.2 + d), name: `kenney/impactWood_light_00${i}`, gain: 0.35 })),
  ...[B.p1, B.p2, B.g1, B.p3].map((s) => ({ at: at(s), name: "kenney/click_002", gain: 0.3 })),
  // The stops: a switch, a tick a second, a bell when the answer lands.
  ...TURN_TIMES.flatMap((x) => [
    { at: at(x.at), name: "kenney/switch_004", gain: 0.4 },
    ...[0, 1, 2].map((c) => ({ at: at(x.at + 0.1 + c * ((FREEZE_LEN - 0.3) / 3)), name: "kenney/tick_002", gain: 0.45 })),
    { at: at(x.reveal), name: "kenney/confirmation_001", gain: 0.3 },
  ]),
  // The runs: a click a call, the eviction, and the verdict.
  ...[RUN1, RUN2].flatMap((r) => Array.from({ length: 6 }, (_, i) => ({ at: at(r + i * STEP), name: "kenney/click_003", gain: 0.3 }))),
  { at: at(RUN1 + 3 * STEP), name: "kenney/impactSoft_heavy_000", gain: 0.45 },
  { at: at(RUN1 + 4 * STEP), name: "kenney/error_004", gain: 0.45 },
  { at: at(RUN2 + 3 * STEP), name: "kenney/impactSoft_heavy_000", gain: 0.35 },
  { at: at(RUN2 + 5 * STEP + 0.25), name: "kenney/confirmation_001", gain: 0.35 },
  { at: at(B.came11 - 0.1), name: "kenney/impactSoft_heavy_000", gain: 0.45 },
  { at: at(B.million15), name: "kenney/impactWood_light_002", gain: 0.4 },
  { at: at(B.shift15 + 0.6), name: "kenney/impactSoft_heavy_000", gain: 0.5 },
  ...[0, 0.15, 0.3].map((d) => ({ at: at(B.node17 - 0.1 + d), name: "kenney/impactWood_light_003", gain: 0.3 })),
  { at: at(B.past19 - 0.2), name: "kenney/click_004", gain: 0.35 },
  ...[0, 0.45, 0.9].map((d) => ({ at: at(B.walk19 + d), name: "kenney/tick_001", gain: 0.3 })),
  { at: at(B.evict20), name: "kenney/error_004", gain: 0.3 },
  { at: at(B.remove21 - 0.1), name: "kenney/impactSoft_heavy_000", gain: 0.4 },
  ...NEEDLE_MOVES.map((m) => ({ at: at(m.at), name: m.up ? "kenney/click_005" : "kenney/drop_002", gain: 0.3 })),
  { at: at(B.round22 - 0.4), name: "kenney/impactBell_heavy_000", gain: 0.3 },
];

export const LruCacheReel: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  return (
    <VerticalShell>
      <Head t={t} />
      <Board t={t} />
      <Captions frame={frame} />
      <Sequence durationInFrames={VOICE_END + 10} layout="none">
        <Audio src={staticFile("vr79/voice.mp3")} volume={1.15} />
      </Sequence>
      <Audio src={staticFile("vr79/keys.wav")} volume={1} />
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </VerticalShell>
  );
};
