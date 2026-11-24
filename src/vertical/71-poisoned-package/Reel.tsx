import {
  Audio,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import run from "../../../curriculum/vertical/71-poisoned-package/runs/pth-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { VerticalShell } from "../../shared/vertical/VerticalShell";
import { clamp, FPS } from "../../shared/video/timing";
import { LINES, STEMS, VOICE_END, wordAt } from "./lines";

const S = (n: number) => STEMS[n - 1].startS;
const at = (seconds: number) => Math.round(seconds * FPS);

/**
 * The Blender film runs to 1.6 s after the last word, at 24 fps, the same END
 * as `scripts/blender/poisoned-package/film.py`. The reel stops on its last frame.
 */
const BLENDER_FRAMES = Math.floor((STEMS[13].endS + 1.6) * 24);
export const REEL_DURATION = Math.floor((BLENDER_FRAMES / 24) * FPS);

// The film's beats, by the same rules as film.py, in seconds.
const RUN1: [number, number] = [0.1, 0.55];
const RUN2: [number, number] = [1.55, 2.05];
const T_UNINSTALL_CMD: [number, number] = [S(8) + 0.25, S(8) + 1.05];
const SENDS = [RUN1[1] + 0.15, RUN2[1] + 0.15, T_UNINSTALL_CMD[1] + 0.2];
const T_AFTER: [number, number] = [T_UNINSTALL_CMD[1] + 1.3, T_UNINSTALL_CMD[1] + 1.9];
const T_BOX_GONE = T_UNINSTALL_CMD[1] + 0.9;
const T_HANDS = wordAt("hands", S(2));
const T_LINE = wordAt("oneline", S(4));
const T_TESTS = wordAt("tests", S(5));
const T_PIP = wordAt("pip", S(5));
const T_TOKENS = wordAt("tokens", S(6));
const T_31 = wordAt("thirtyone", S(10));
const T_ELEVEN = wordAt("eleven", S(11));
const T_HASH = wordAt("hash", S(12));
const T_CHECKED = wordAt("checked", S(12));
const T_CHANGE = wordAt("change", S(13));
const T_NEW_KEYS = T_CHANGE + 0.6;

/** Her typing, the same windows film.py moves her paws in. */
const TYPING: Array<[number, number]> = [RUN1, RUN2, T_UNINSTALL_CMD, T_AFTER];

/**
 * The inserts that show our own sandbox run: what fires it, what it sent,
 * and pip refusing a changed file. The incident's times are credited on the
 * screen itself.
 */
const INSERTS: Array<[number, number]> = [
  [S(5) - 0.05, S(6) - 0.05],
  [T_TOKENS - 0.7, S(7) - 0.05],
  [S(12) - 0.05, S(13) - 0.05],
];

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
    {`Our harmless rebuild, Python ${run.conditions.python},\nnothing leaves the machine. Run committed.`}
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

/** Keys under her paws while she types. */
const keys = ([from, to]: [number, number]) =>
  Array.from({ length: Math.floor((to - from) / 0.11) }, (_, i) => ({
    at: at(from + i * 0.11 + 0.03 * Math.sin(i * 2.3)),
    name: `kenney/click_00${2 + ((i * 3) % 4)}`,
    gain: 0.22,
  }));

const CUES = [
  ...TYPING.flatMap(keys),
  /* Every send: the alert, then the keys into the slot. */
  ...SENDS.flatMap((t) => [
    { at: at(t), name: "kenney/error_004", gain: 0.45 },
    { at: at(t + 0.75), name: "kenney/drop_002", gain: 0.4 },
  ]),
  /* Hands off the keyboard. */
  { at: at(T_HANDS), name: "kenney/impactSoft_heavy_000", gain: 0.45 },
  /* The one-line file. */
  { at: at(T_LINE + 0.2), name: "kenney/impactBell_heavy_000", gain: 0.35 },
  { at: at(T_LINE + 2.1), name: "kenney/switch_003", gain: 0.4 },
  /* Each start it fires on. */
  { at: at(S(5) + 0.2), name: "tick", gain: 0.4 },
  { at: at(T_TESTS), name: "tick", gain: 0.4 },
  { at: at(T_PIP), name: "tick", gain: 0.4 },
  /* What it sent. */
  ...[0, 1, 2].map((i) => ({ at: at(T_TOKENS - 0.6 + 0.35 * i), name: "kenney/impactWood_light_00" + i, gain: 0.45 })),
  /* The box leaves the shelf. */
  { at: at(T_BOX_GONE - 0.2), name: "swap", gain: 0.35 },
  /* Thirty-one minutes, and her install inside it. */
  { at: at(T_31 + 0.1), name: "kenney/impactSoft_heavy_000", gain: 0.5 },
  { at: at(T_ELEVEN), name: "kenney/click_004", gain: 0.5 },
  /* The lockfile, and pip refusing the changed file. */
  { at: at(T_HASH), name: "kenney/switch_004", gain: 0.45 },
  { at: at(T_CHECKED - 0.2), name: "reject", gain: 0.45 },
  /* New keys. */
  { at: at(T_CHANGE + 0.1), name: "dissolve", gain: 0.45 },
  { at: at(T_NEW_KEYS + 0.4), name: "kenney/confirmation_001", gain: 0.45 },
];

export const PoisonedPackageReel: React.FC = () => {
  const frame = useCurrentFrame();
  const line = LINES.find((l) => frame >= l.from && frame < l.to);
  return (
    <VerticalShell>
      <OffthreadVideo
        src={staticFile("vr71/office.mp4")}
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
      {INSERTS.filter(([a, b]) => frame >= at(a) && frame < at(b)).map(([a]) => (
        <Provenance key={a} frame={frame} from={a} />
      ))}
      {line ? <Line text={line.text} first={line.from === 0} /> : null}
      <Sequence durationInFrames={VOICE_END + 10} layout="none">
        <Audio src={staticFile("vr71/voice.mp3")} volume={1.12} />
      </Sequence>
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </VerticalShell>
  );
};
