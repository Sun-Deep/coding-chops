import {
  AbsoluteFill,
  Audio,
  interpolate,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
} from "remotion";
import words from "../../../curriculum/vertical/95-terminal-shortcuts/audio/captions/edit.json";
import { Sfx } from "../../shared/primitives/Sfx";
import { buildLines } from "../../shared/vertical/EggPotatoCaptions";
import { FPS } from "../../shared/video/timing";
import { DeskSubtitle } from "./Subtitle";
import timeline from "./timeline.json";

/**
 * VR95, 10 terminal shortcuts. The whole picture is the Blender film
 * (`scripts/blender/terminal-shortcuts/film.py`, encoded to
 * public/vr95/film.mp4): the list, the title and the channel mark are objects
 * on the desk. This adds the voice, the subtitles and the sound of the keys.
 *
 * The beats are in `timeline.json`, written by `timeline.py`.
 */

type Word = { text: string; startMs: number; endMs: number };
const Wd = words as Word[];
export const SHORTCUTS_FRAMES = Math.round(timeline.end * FPS);

export const PHRASES: string[] = [
  "For God's sake,",
  "why is the typo",
  "always at the start?",
  "Control A, Pip.",
  "That's it?",
  "I've held that arrow key",
  "for six years!",
  "There are nine more.",
  "Save this",
  "before you cry.",
];
const LINES = buildLines(PHRASES, Wd, Wd[Wd.length - 1].endMs / 1000);

export const TerminalShortcutsReel: React.FC = () => {
  const f = useCurrentFrame();
  const line = LINES.find((l) => f >= l.from && f < l.to);
  return (
    <AbsoluteFill style={{ background: "#0B0B0D" }}>
      <OffthreadVideo
        src={staticFile("vr95/film.mp4")}
        muted
        style={{ width: 1080, height: 1920 }}
      />
      {line ? (
        <DeskSubtitle
          text={line.text}
          opacity={interpolate(
            f,
            [line.from - 1, line.from + 2, line.to - 3, line.to],
            [0, 1, 1, 0],
            { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
          )}
        />
      ) : null}
      <Audio src={staticFile("vr95/voice.mp3")} volume={1.3} />
      {CUES.map((c, i) => (
        <Sfx key={i} {...c} />
      ))}
    </AbsoluteFill>
  );
};

// Sound: only what lands on the desk -------------------------------------------------------
const at = (s: number) => Math.max(0, Math.round(s * FPS));
type Cue = { at: number; name: string; gain?: number; playbackRate?: number };
/** A heavy key taking a whole bear: a wooden thock, the switch, the spring back. */
const stomp = (t: number, weight: number, pitch: number): Cue[] => [
  {
    at: at(t),
    name: "kenney/impactWood_medium_001",
    gain: 0.42 * weight,
    playbackRate: pitch,
  },
  {
    at: at(t),
    name: "kenney/impactSoft_heavy_000",
    gain: 0.3 * weight,
    playbackRate: pitch * 1.1,
  },
  { at: at(t), name: "kenney/switch_003", gain: 0.35 * weight },
  { at: at(t + 0.18), name: "kenney/click_003", gain: 0.2, playbackRate: 1.1 },
];
const [A, ...NINE] = timeline.press;
const typed = timeline.states.filter(
  (s) => !s.active && s.at > A && s.at < NINE[0],
);
const CUES: Cue[] = [
  ...timeline.stomps.flatMap((t, i) =>
    stomp(t, 0.85, 0.92 + 0.03 * ((i * 3) % 4)),
  ),
  // The leap across the board, then Control A.
  {
    at: at(timeline.leap[0]),
    name: "plate-swish",
    gain: 0.32,
    playbackRate: 1.4,
  },
  { at: at(4.7), name: "kenney/switch_004", gain: 0.4 },
  ...stomp(A, 1.15, 0.82),
  // The typo goes: three keys.
  ...typed.map((s, i) => ({
    at: at(s.at),
    name: `kenney/click_00${2 + (i % 2)}`,
    gain: 0.32,
  })),
  // Mochi back on Ctrl, and the nine, climbing a little each time.
  { at: at(NINE[0] - 0.2), name: "kenney/switch_004", gain: 0.35 },
  ...NINE.flatMap((t, i) => stomp(t, 0.9, 0.86 + 0.025 * i)),
  // Logged out, and back to the arrow.
  {
    at: at(NINE[8] + 0.08),
    name: "kenney/confirmation_001",
    gain: 0.3,
  },
  {
    at: at(timeline.home[0]),
    name: "plate-swish",
    gain: 0.28,
    playbackRate: 1.5,
  },
];
