import {
  Audio,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import run from "../../../curriculum/vertical/70-leaked-password/runs/leak-01.json";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { VerticalShell } from "../../shared/vertical/VerticalShell";
import { clamp, FPS } from "../../shared/video/timing";
import { LINES, STEMS, VOICE_END, wordAt } from "./lines";

const S = (n: number) => STEMS[n - 1].startS;
const at = (seconds: number) => Math.round(seconds * FPS);

/**
 * The Blender film runs to 1.6 s after the last word, at 24 fps, the same END
 * as `scripts/blender/leaked-password/film.py`. The reel stops on its last frame.
 */
const BLENDER_FRAMES = Math.floor((STEMS[13].endS + 1.6) * 24);
export const REEL_DURATION = Math.floor((BLENDER_FRAMES / 24) * FPS);

// The film's beats, by the same rules as film.py, in seconds.
const T_DELETED = wordAt("deleted", S(1));
const T_NEW = T_DELETED - 1.2;
const T_PUSH1 = T_DELETED - 0.3;
const T_OLD = wordAt("old", S(2));
const T_COMMAND = wordAt("command", S(4));
const T_FINDS = wordAt("finds", S(4));
const T_SQUASH = wordAt("squash", S(5));
const T_FORCE = wordAt("force", S(5));
const T_FORCE_OUT = T_FORCE + 0.55;
const T_DESK_FORCE = T_FORCE + 0.95;
const T_SAM = wordAt("sam", S(6));
const T_THOUSAND = wordAt("three", S(8));
const T_CHANGE = wordAt("password", S(10));
const T_COPY = wordAt("copy", S(10));
const T_GITIGNORE = wordAt("gitignore", S(12));
const T_ACTS = wordAt("acts", S(12));
const T_STAYS = wordAt("stays", S(14));
const T_IGNORE_COMMIT = T_GITIGNORE + 0.9;
const T_STATUS = T_ACTS + 0.3;
const T_LAST_PUSH = T_STAYS + 0.7;

/** Her typing, the same windows film.py moves her paws in. */
const TYPING: Array<[number, number]> = [
  [0.0, T_PUSH1],
  [T_SQUASH - 0.3, T_FORCE + 0.45],
  [T_CHANGE - 0.05, T_CHANGE + 1.05],
  [T_GITIGNORE + 0.1, T_ACTS + 0.15],
  [T_STAYS - 0.25, T_LAST_PUSH],
];

/**
 * The search insert, as film.py cuts it: the only stretch with our own
 * measurement on screen. Toyota's figures are credited on the screen itself.
 */
const INSERTS: Array<[number, number]> = [[S(4) - 0.05, T_FORCE + 0.75]];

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
    {`Measured with git ${run.conditions.git} on a copy of\nthe story's repository, run committed.`}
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
  /* Her second commit lands, and goes up. */
  { at: at(T_NEW), name: "kenney/impactWood_light_001", gain: 0.5 },
  { at: at(T_PUSH1), name: "send", gain: 0.4 },
  { at: at(T_PUSH1 + 0.6), name: "land", gain: 0.35 },
  /* "the old one still has it" */
  { at: at(T_OLD), name: "kenney/glass_003", gain: 0.45 },
  /* The search finds it. */
  { at: at(T_COMMAND + 0.25), name: "kenney/click_004", gain: 0.5 },
  { at: at(T_FINDS + 0.1), name: "kenney/impactBell_heavy_000", gain: 0.4 },
  /* Squash, force push, and the old blocks fall off main. */
  { at: at(T_SQUASH + 0.8), name: "swap", gain: 0.4 },
  { at: at(T_FORCE_OUT), name: "kenney/switch_004", gain: 0.5 },
  { at: at(T_DESK_FORCE + 0.05), name: "kenney/drop_002", gain: 0.5 },
  { at: at(T_DESK_FORCE + 0.7), name: "kenney/impactWood_medium_001", gain: 0.55 },
  /* Sam's copy, still orange. */
  { at: at(T_SAM + 0.1), name: "kenney/glass_003", gain: 0.4 },
  /* Toyota's number. */
  { at: at(T_THOUSAND + 0.1), name: "kenney/impactSoft_heavy_000", gain: 0.5 },
  /* The password changes, and every copy of the old one goes dead. */
  { at: at(T_COPY), name: "dissolve", gain: 0.5 },
  /* .gitignore, and a clean status. */
  { at: at(T_IGNORE_COMMIT), name: "kenney/impactWood_light_002", gain: 0.45 },
  { at: at(T_STATUS), name: "kenney/confirmation_001", gain: 0.45 },
  /* The last push goes up without the file. */
  { at: at(T_LAST_PUSH), name: "send", gain: 0.35 },
  { at: at(T_LAST_PUSH + 0.6), name: "land", gain: 0.35 },
];

export const LeakedPasswordReel: React.FC = () => {
  const frame = useCurrentFrame();
  const line = LINES.find((l) => frame >= l.from && frame < l.to);
  return (
    <VerticalShell>
      <OffthreadVideo
        src={staticFile("vr70/office.mp4")}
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
        <Audio src={staticFile("vr70/voice.mp3")} volume={1.12} />
      </Sequence>
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </VerticalShell>
  );
};
