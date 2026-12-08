import { interpolate } from "remotion";
import { FPS } from "../video/timing";

/**
 * Captions with the speaker's flat face beside them, for the short voiced
 * reels with Egg and Potato. `buildLines` matches hand-broken phrases to
 * whisper's words letter for letter and times each phrase by its first word;
 * a phrase holds until the next one or 0.6 s after its last word.
 */
type Token = { text: string; startMs: number; endMs: number };
type Row = { speaker: string; startS: number; endS: number };
export type Line = { from: number; to: number; text: string };

const bare = (text: string) => text.toLowerCase().replace(/[^a-z0-9]/g, "");
export const buildLines = (
  phrases: string[],
  words: Token[],
  endS: number,
): Line[] => {
  const out: Array<Line & { lastS: number }> = [];
  let at = 0;
  for (const phrase of phrases) {
    const first = words[at];
    if (!first) throw new Error(`Caption ran out of words at "${phrase}"`);
    let have = "";
    while (at < words.length && have.length < bare(phrase).length) {
      have += bare(words[at].text);
      at += 1;
    }
    if (have !== bare(phrase))
      throw new Error(`Caption "${phrase}" does not match "${have}"`);
    out.push({
      from: Math.round((first.startMs / 1000) * FPS),
      to: 0,
      text: phrase,
      lastS: words[at - 1].endMs / 1000,
    });
  }
  if (at !== words.length) throw new Error("Captions left words unshown");
  return out.map((l, i) => {
    const next = out[i + 1]?.from ?? Math.round((endS + 0.9) * FPS);
    return {
      from: l.from,
      text: l.text,
      to: Math.min(
        next,
        Math.max(Math.round((l.lastS + 0.6) * FPS), l.from + 12),
      ),
    };
  });
};

const INK = "#F2F2F4";

const Egg: React.FC<{ open: number; blink: number }> = ({ open, blink }) => (
  <svg width={112} height={140} viewBox="0 0 112 140">
    <path
      d="M56 6 C88 6 106 52 106 84 C106 116 84 134 56 134 C28 134 6 116 6 84 C6 52 24 6 56 6 Z"
      fill="#F4EEE3"
    />
    <ellipse cx={30} cy={96} rx={9} ry={5} fill="#FF8FA3" opacity={0.8} />
    <ellipse cx={82} cy={96} rx={9} ry={5} fill="#FF8FA3" opacity={0.8} />
    {[38, 74].map((x) => (
      <g key={x}>
        <ellipse
          cx={x}
          cy={78}
          rx={10}
          ry={12 * (1 - 0.9 * blink)}
          fill="#FFFFFF"
          stroke="#D9D2C6"
          strokeWidth={1}
        />
        <circle cx={x} cy={79} r={6.5 * (1 - 0.9 * blink)} fill="#3F6FA8" />
        <circle cx={x} cy={79} r={3.6 * (1 - 0.9 * blink)} fill="#07070B" />
        <circle cx={x - 2} cy={76} r={1.6} fill="#FFFFFF" opacity={1 - blink} />
        <path
          d={`M${x - 11} ${66} q11 -7 22 0`}
          stroke="#5B4030"
          strokeWidth={3}
          fill="none"
          strokeLinecap="round"
        />
      </g>
    ))}
    <ellipse cx={56} cy={106} rx={9} ry={2 + 11 * open} fill="#3A0F1A" />
    <path
      d="M70 18 q10 -8 16 2 q-8 4 -16 -2 Z M70 18 q-12 -6 -14 6 q8 0 14 -6 Z"
      fill="#E2557A"
    />
  </svg>
);

const Potato: React.FC<{ open: number; blink: number }> = ({ open, blink }) => (
  <svg width={124} height={128} viewBox="0 0 124 128">
    <path
      d="M60 14 C92 10 116 34 118 66 C120 100 96 122 62 122 C28 122 6 102 6 70 C6 38 28 18 60 14 Z"
      fill="#B88A55"
    />
    <circle cx={34} cy={40} r={3} fill="#8A6236" />
    <circle cx={96} cy={96} r={3} fill="#8A6236" />
    <circle cx={22} cy={88} r={2.5} fill="#8A6236" />
    <path d="M62 14 v-10" stroke="#7FA650" strokeWidth={3} />
    <ellipse cx={55} cy={4} rx={7} ry={3} fill="#8CC152" />
    <ellipse cx={69} cy={4} rx={7} ry={3} fill="#8CC152" />
    {[42, 82].map((x) => (
      <g key={x}>
        <ellipse
          cx={x}
          cy={64}
          rx={10}
          ry={11 * (1 - 0.9 * blink)}
          fill="#FFFFFF"
        />
        <circle cx={x} cy={65} r={6 * (1 - 0.9 * blink)} fill="#4A6B3A" />
        <circle cx={x} cy={65} r={3.3 * (1 - 0.9 * blink)} fill="#07070B" />
        <circle
          cx={x}
          cy={64}
          r={16}
          fill="none"
          stroke="#1A1410"
          strokeWidth={4}
        />
        <path
          d={`M${x - 12} ${42} q12 -6 24 0`}
          stroke="#3A2616"
          strokeWidth={5}
          fill="none"
          strokeLinecap="round"
        />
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

export const EggPotatoCaptions: React.FC<{
  frame: number;
  lines: Line[];
  rows: Row[];
  envelope: Record<string, number[]>;
}> = ({ frame, lines, rows, envelope }) => {
  const i = lines.findIndex((l) => frame >= l.from && frame < l.to);
  if (i < 0) return null;
  const line = lines[i];
  const t = frame / FPS;
  const row = rows.find(
    (x) => line.from / FPS >= x.startS - 0.3 && line.from / FPS < x.endS,
  );
  const who = row?.speaker === "potato" ? "potato" : "egg";
  const open = Math.min(1, envelope[who]?.[frame] ?? 0);
  const k = interpolate(
    frame,
    [line.from, line.from + 5, line.to - 5, line.to],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );
  return (
    <div
      style={{
        position: "absolute",
        left: 96,
        width: 834,
        bottom: 1920 - 1460,
        display: "flex",
        alignItems: "flex-end",
        gap: 22,
      }}
    >
      <div
        style={{ flex: "0 0 124px", display: "flex", justifyContent: "center" }}
      >
        {who === "egg" ? (
          <Egg open={open} blink={blinkAt(t, 0.3)} />
        ) : (
          <Potato open={open} blink={blinkAt(t, 1.1)} />
        )}
      </div>
      <div
        style={{
          opacity: k,
          whiteSpace: "pre-line",
          color: INK,
          paddingBottom: 6,
          fontSize: 38,
          fontWeight: 600,
          letterSpacing: "-0.012em",
          lineHeight: 1.3,
        }}
      >
        {line.text}
      </div>
    </div>
  );
};

export { Egg as EggFace, Potato as PotatoFace };
