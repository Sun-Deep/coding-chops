import {
  Audio,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { VerticalShell } from "../../shared/vertical/VerticalShell";
import { ACCENT } from "../../shared/vertical/palette";
import { clamp, FPS } from "../../shared/video/timing";
import { LINES, STEMS, VOICE_END, wordFrame } from "./lines";

/** The voice ends at 60.6 s and the last joke needs a beat after it. */
export const REEL_DURATION = Math.round(61.5 * FPS);

/** Bao's push lands on "There," and the clock stops with it. */
const LANDED = wordFrame("there", 47);

/**
 * Time since the force push. The one orange thing on screen, and it shares a
 * row with the mark rather than sitting on top of it.
 */
const Clock: React.FC<{ frame: number }> = ({ frame }) => {
  const seconds = Math.floor(Math.min(frame, LANDED) / FPS);
  const fade = interpolate(
    frame,
    [LANDED + 2 * FPS, LANDED + 2.6 * FPS],
    [1, 0],
    clamp,
  );
  return (
    <div
      style={{
        position: "absolute",
        top: 186,
        right: 96,
        display: "flex",
        alignItems: "baseline",
        gap: 14,
        opacity: fade,
        fontFamily: theme.monoFamily,
        color: ACCENT,
        fontVariantNumeric: "tabular-nums",
        textShadow: "0 2px 12px rgba(0,0,0,.85)",
      }}
    >
      <span style={{ fontSize: 23, fontWeight: 600, letterSpacing: "0.02em" }}>
        since push
      </span>
      <span style={{ fontSize: 64, fontWeight: 800 }}>
        0:{String(seconds).padStart(2, "0")}
      </span>
    </div>
  );
};

/** The conditions, the first thing a comment thread asks for. */
const Provenance: React.FC<{ frame: number }> = ({ frame }) => (
  <div
    style={{
      position: "absolute",
      top: 190,
      right: 96,
      textAlign: "right",
      whiteSpace: "pre-line",
      opacity: interpolate(
        frame,
        [wordFrame("why", 55), wordFrame("why", 55) + 18],
        [0, 1],
        clamp,
      ),
      fontFamily: theme.monoFamily,
      fontSize: 21,
      lineHeight: 1.35,
      color: "#F8F5EA",
      textShadow: "0 1px 8px rgba(0,0,0,.9)",
    }}
  >
    {
      "Measured on git 2.53.0, 47 commits, 5 people.\nA protected main blocks force pushes."
    }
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

const at = (seconds: number) => Math.round(seconds * FPS);

/** Her heart, under the whisper, until he answers. */
const heart = (start: number, end: number, gap: number) =>
  Array.from({ length: Math.floor((end - start) / gap) }, (_, i) => ({
    at: at(start + i * gap),
    name: "kenney/impactSoft_heavy_000",
    gain: 0.55,
    playbackRate: 0.55,
  }));

/** Key clicks, one per character typed on screen. */
const keys = (start: number, count: number, gap: number) =>
  Array.from({ length: count }, (_, i) => ({
    at: at(start + i * gap),
    name: `kenney/click_00${2 + (i % 4)}`,
    gain: 0.45,
  }));

const CUES = [
  { at: 0, name: "kenney/impactSoft_heavy_000", gain: 0.55 },
  ...heart(0.35, STEMS[1].startS, 0.62),
  /* The cut to the tub: a drip into the water. */
  { at: wordFrame("and", 4), name: "kenney/drop_002", gain: 0.35 },
  /* His sigh lifts the water and the duck knocks the side. */
  {
    at: at(STEMS[1].startS + 0.9),
    name: "kenney/drop_002",
    gain: 0.25,
    playbackRate: 0.8,
  },
  {
    at: at(STEMS[1].startS + 1.0),
    name: "kenney/impactWood_light_002",
    gain: 0.18,
  },
  /* The line she typed lights up as she says it. */
  { at: wordFrame("git"), name: "kenney/switch_003", gain: 0.35 },
  /* She types her push back, and it fails. */
  ...keys(wordFrame("push", 12) / FPS, 18, 0.075),
  { at: at(STEMS[3].startS - 0.25), name: "kenney/error_004", gain: 0.5 },
  /* "Don't." */
  { at: at(STEMS[6].startS), name: "kenney/impactSoft_heavy_000", gain: 0.5 },
  /* What a teammate's pull prints, cheerfully. */
  {
    at: wordFrame("rewrites"),
    name: "kenney/confirmation_001",
    gain: 0.35,
  },
  /* Her heart again, faster, under "too late". */
  ...heart(STEMS[7].startS, STEMS[8].startS, 0.46),
  /* Two pings in the team chat. */
  { at: wordFrame("jun", 31), name: "kenney/glass_003", gain: 0.45 },
  { at: wordFrame("anas", 31), name: "kenney/glass_003", gain: 0.45 },
  /* He sits up out of the water. */
  { at: at(STEMS[8].startS), name: "kenney/drop_002", gain: 0.55 },
  {
    at: at(STEMS[8].startS + 0.08),
    name: "kenney/drop_002",
    gain: 0.4,
    playbackRate: 0.75,
  },
  {
    at: at(STEMS[8].startS + 0.2),
    name: "kenney/impactWood_medium_001",
    gain: 0.35,
  },
  /* She types "ANA DON'T PULL". */
  ...keys(STEMS[8].startS + 0.4, 10, 0.08),
  /* One tick for each character of the hash as she reads it. */
  ...Array.from({ length: 7 }, (_, i) => ({
    at: at(
      STEMS[9].startS +
        0.1 +
        (i + 0.5) * ((STEMS[9].endS - STEMS[9].startS - 0.5) / 7),
    ),
    name: "kenney/tick_002",
    gain: 0.5,
  })),
  /* His command, then Enter. */
  ...keys(STEMS[10].startS + 0.1, 20, 0.08),
  { at: wordFrame("there", 47), name: "kenney/switch_004", gain: 0.7 },
  {
    at: wordFrame("there", 47) + 6,
    name: "kenney/confirmation_001",
    gain: 0.45,
  },
  /* The lease, typed and refused. */
  ...keys(STEMS[11].startS, 14, 0.08),
  { at: wordFrame("refuses"), name: "kenney/error_004", gain: 0.45 },
  /* The tile flips to 0. */
  {
    at: wordFrame("nobody") - Math.round(0.25 * FPS),
    name: "kenney/impactWood_light_001",
    gain: 0.6,
  },
];

const TICKS = Array.from({ length: Math.floor(LANDED / FPS) }, (_, i) =>
  at(i + 1),
);

export const ForcePushReel: React.FC = () => {
  const frame = useCurrentFrame();
  const line = LINES.find((l) => frame >= l.from && frame < l.to);
  return (
    <VerticalShell>
      <OffthreadVideo
        src={staticFile("vr65/attic.mp4")}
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
      <Clock frame={frame} />
      {line ? <Line text={line.text} first={line.from === 0} /> : null}
      <Provenance frame={frame} />
      <Sequence durationInFrames={VOICE_END + 10} layout="none">
        <Audio src={staticFile("vr65/voice.mp3")} />
      </Sequence>
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
      {TICKS.map((t) => (
        <Sfx key={`tick-${t}`} at={t} name="kenney/tick_001" gain={0.22} />
      ))}
    </VerticalShell>
  );
};
