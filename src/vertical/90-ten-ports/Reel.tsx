import {
  interpolate,
  OffthreadVideo,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { theme } from "../../shared/brand/theme";
import { Sfx } from "../../shared/primitives/Sfx";
import { LEFT, RIGHT } from "../../shared/vertical/geometry";
import { Narration } from "../../shared/vertical/Narration";
import { ACCENT } from "../../shared/vertical/palette";
import { Watermark } from "../../shared/vertical/Watermark";
import { FPS } from "../../shared/video/timing";
import signs from "./signs.json";
import timing from "./timing.json";

/**
 * VR90, ten ports. A silent cheat sheet in the format of the page's biggest
 * reel (10 Git Commands, 2.48M): all ten facts on screen for the whole cut.
 *
 * The film is a cutaway building (`scripts/blender/ten-ports/film.py`): one
 * server, one IP address, ten rooms. Packets come in on the cable, rise up the
 * glass shaft and slide into the room whose port they carry. Each room's sign
 * band gets its words here, mapped onto the band's four corners as the film
 * projected them for that frame, so the words sit on the sign in perspective.
 */
export const TEN_PORTS_FRAMES = 13 * FPS;

const GROUND = "#0B0B0D";
const at = (s: number) => Math.round(s * FPS);
const clampOpts = {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
} as const;

export const PORTS = [22, 25, 53, 80, 443, 3000, 3306, 5432, 6379, 27017];
/** The bold line: what it's for, or for the data stores, what it is. */
const WHAT: Record<number, string> = {
  22: "Log into servers",
  25: "Send email",
  53: "Names to IPs",
  80: "Websites",
  443: "Secure websites",
  3000: "Your local app",
  3306: "MySQL",
  5432: "PostgreSQL",
  6379: "Redis",
  27017: "MongoDB",
};
/** The small line under it. */
const KIND: Record<number, string> = {
  22: "SSH",
  25: "SMTP",
  53: "DNS",
  80: "HTTP",
  443: "HTTPS",
  3000: "Dev server",
  3306: "Database",
  5432: "Database",
  6379: "Cache",
  27017: "Database",
};

const LINES = [
  { from: at(0.1), to: at(4.0), text: "Every packet carries a port number." },
  {
    from: at(4.2),
    to: at(9.0),
    text: "The port picks which program gets it.",
  },
  {
    from: at(9.3),
    to: at(12.9),
    emphasis: true,
    text: (
      <>
        <span style={{ color: ACCENT }}>Save this.</span> You'll need it.
      </>
    ),
  },
];

// The label is laid out in this box, then mapped onto the sign's quad.
const BOX_W = 330;
const BOX_H = 80;

type Pt = readonly number[];
/** CSS matrix3d taking the BOX_W x BOX_H rectangle onto quad q (tl, tr, br, bl). */
const homography = (q: readonly Pt[]): string => {
  const src = [
    [0, 0],
    [BOX_W, 0],
    [BOX_W, BOX_H],
    [0, BOX_H],
  ];
  const rows: number[][] = [];
  for (let k = 0; k < 4; k++) {
    const [x, y] = src[k];
    const [u, v] = q[k];
    rows.push([x, 0, y, 0, 1, 0, -x * u, -y * u, u]);
    rows.push([0, x, 0, y, 0, 1, -x * v, -y * v, v]);
  }
  // Gaussian elimination on the 8 x 9 augmented matrix.
  for (let c = 0; c < 8; c++) {
    let p = c;
    for (let r = c + 1; r < 8; r++)
      if (Math.abs(rows[r][c]) > Math.abs(rows[p][c])) p = r;
    [rows[c], rows[p]] = [rows[p], rows[c]];
    for (let r = 0; r < 8; r++) {
      if (r === c) continue;
      const f = rows[r][c] / rows[c][c];
      for (let k = c; k < 9; k++) rows[r][k] -= f * rows[c][k];
    }
  }
  const [A, B, C, D, E, F, G, H] = rows.map((r, i) => r[8] / r[i]);
  return `matrix3d(${A},${B},0,${G},${C},${D},0,${H},0,0,1,0,${E},${F},0,1)`;
};

export const Sign: React.FC<{ i: number; frame: number; t: number }> = ({
  i,
  frame,
  t,
}) => {
  const port = PORTS[i];
  const quad = signs[Math.min(frame, signs.length - 1)][i];
  const arrive = timing.arrive[i];
  const on =
    interpolate(t, [arrive - 0.25, arrive], [0, 1], clampOpts) *
    interpolate(t, [arrive + 0.55, arrive + 0.8], [1, 0], clampOpts);
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: BOX_W,
        height: BOX_H,
        transformOrigin: "0 0",
        transform: homography(quad),
        display: "flex",
        alignItems: "center",
        gap: 14,
        padding: "0 14px",
        boxSizing: "border-box",
      }}
    >
      <div
        style={{
          fontFamily: theme.monoFamily,
          fontSize: port >= 10000 ? 42 : 46,
          fontWeight: 700,
          letterSpacing: "-0.03em",
          color: on > 0.5 ? ACCENT : "#F4F1EA",
        }}
      >
        {port}
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 2 }}>
        <div
          style={{
            fontFamily: theme.fontFamily,
            fontSize: 25,
            fontWeight: 800,
            letterSpacing: "-0.02em",
            lineHeight: 1.05,
            color: "#F4F1EA",
            whiteSpace: "nowrap",
          }}
        >
          {WHAT[port]}
        </div>
        <div
          style={{
            fontFamily: theme.monoFamily,
            fontSize: 15,
            fontWeight: 500,
            letterSpacing: "0.14em",
            textTransform: "uppercase",
            color: "#A3A5AA",
            whiteSpace: "nowrap",
          }}
        >
          {KIND[port]}
        </div>
      </div>
    </div>
  );
};

const Headline: React.FC = () => (
  <div
    style={{
      position: "absolute",
      left: LEFT,
      width: RIGHT - LEFT,
      top: 244,
      textAlign: "center",
      fontFamily: theme.fontFamily,
      fontSize: 84,
      fontWeight: 800,
      letterSpacing: "-0.05em",
      lineHeight: 1.0,
      whiteSpace: "nowrap",
      color: "#F2F2F4",
    }}
  >
    <span style={{ color: ACCENT }}>10 ports</span> every
    <br />
    developer should know
  </div>
);

export const TenPortsReel: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: GROUND,
        overflow: "hidden",
      }}
    >
      <OffthreadVideo
        src={staticFile("vr90/film.mp4")}
        muted
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: 1080,
          height: 1920,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: 1080,
          height: 470,
          background: `linear-gradient(${GROUND}E6 0px, ${GROUND}D0 380px, ${GROUND}00 470px)`,
        }}
      />
      {PORTS.map((p, i) => (
        <Sign key={p} i={i} frame={f} t={t} />
      ))}
      <Headline />
      <Narration lines={LINES} />
      <Watermark />
      {CUES.map((c) => (
        <Sfx key={`${c.name}-${c.at}`} {...c} />
      ))}
    </div>
  );
};

// Sound: the things on screen ---------------------------------------------------
type Cue = { at: number; name: string; gain?: number; playbackRate?: number };
const CUES: Cue[] = [
  ...timing.arrive.flatMap((a, i) => [
    // the packet leaving the cable for the shaft
    {
      at: at(a - timing.travel * 0.78),
      name: "kenney/tick_002",
      gain: 0.25,
      playbackRate: 1.1 + 0.03 * i,
    },
    // landing in the room, then the room's light coming on
    {
      at: at(a),
      name: `kenney/impactWood_light_00${i % 5}`,
      gain: 0.4,
      playbackRate: 1.15,
    },
    {
      at: at(a + 0.05),
      name: "kenney/switch_003",
      gain: 0.35,
      playbackRate: 1.0 + 0.04 * (i % 3),
    },
  ]),
  {
    at: at(timing.arrive[9] + 0.9),
    name: "kenney/impactBell_heavy_000",
    gain: 0.3,
    playbackRate: 0.75,
  },
];
