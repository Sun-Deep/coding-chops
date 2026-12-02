import type { ReactNode } from "react";
import { Easing, interpolate } from "remotion";
import run from "../../../curriculum/vertical/78-url-shortener/runs/shortener-01.json";
import { theme } from "../../shared/brand/theme";
import { ACCENT } from "../../shared/vertical/palette";
import { STEMS, wordAt } from "./lines";

/**
 * The whiteboard for VR78, the URL shortener interview. Each follow-up gets
 * its own picture, drawn while it is asked:
 *
 * 1. Hash: the long URL goes into MD5 and the first seven characters come out
 *    as the code.
 * 2. Clash: a second URL comes out with the same seven characters. Our run's
 *    first clash was at link 27,331; 184,110 of ten million clashed.
 * 3. Counter: a number ticking up, written in base 62; 62⁷ codes last 2,934
 *    years at 100 million a month.
 * 4. One database: three servers ask it for every link; it goes down; each
 *    server takes a block of a million numbers instead.
 * 5. Redirect: 301 and 302 side by side, three clicks each, and what our
 *    click counter sees.
 * 6. The design, as the verdict lands.
 *
 * Orange is what breaks: the clash, the database down, the clicks we lose.
 * Every number is from `runs/shortener-01.json` or arithmetic on it.
 *
 * Layout: mark 190, headline 248 (the question, all the way through), the
 * round dots 352, the board 420 to 1200, captions on the baseline 1460.
 */
const S = (n: number) => STEMS[n - 1].startS;
export const B = {
  md5: wordAt("md5", S(2)),
  first2: wordAt("first", S(2)),
  two: wordAt("two", S(3)),
  same: wordAt("same", S(3)),
  hashed: wordAt("hashed", S(5)),
  clash: wordAt("clash", S(5)),
  n184: wordAt("184000", S(5)),
  counter6: wordAt("counter", S(6)),
  base: wordAt("base", S(6)),
  eighth: wordAt("eighth", S(7)),
  seventh: wordAt("seventh", S(8)),
  years: wordAt("years", S(8)),
  database: wordAt("database", S(9)),
  down: wordAt("down", S(9)),
  block: wordAt("block", S(10)),
  hundred10: wordAt("100", S(10)),
  redirect: wordAt("redirect", S(11)),
  cached: wordAt("cached", S(12)),
  never: wordAt("never", S(12)),
  count: wordAt("count", S(12)),
  answer: wordAt("answer", S(13)),
};
/** When each picture is up: [from, to]. */
export const SCENES = {
  hash: [0, S(3)] as const,
  clash: [S(3), S(6)] as const,
  counter: [S(6), S(9)] as const,
  db: [S(9), S(11)] as const,
  redirect: [S(11), S(13) - 0.4] as const,
  design: [S(13) - 0.4, 999] as const,
};

const OUT = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) } as const;
const BACK = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.34, 1.4, 0.64, 1) } as const;
export const rise = (t: number, a: number, len = 0.3) => interpolate(t, [a, a + len], [0, 1], OUT);
const pop = (t: number, a: number, len = 0.35) => interpolate(t, [a, a + len], [0, 1], BACK);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
/** How visible a scene is: in over 0.35 s at its start, out over 0.3 s before the next. */
const on = (t: number, [a, b]: readonly [number, number]) => rise(t, a - 0.1, 0.35) * (1 - rise(t, b - 0.25, 0.25));

export const INK = "#F2F2F4";
export const DIM = "#8B8B93";
const PANEL = "#15171D";
const EDGE = "#2A2C34";
export const MONO = { fontFamily: theme.monoFamily, fontVariantLigatures: "none" } as const;
const n = (v: number) => v.toLocaleString("en-US");
const first = run.hash7.first;
const shortPath = (u: string) => u.replace("https://", "");

const Box: React.FC<{ x: number; y: number; w: number; h: number; children?: ReactNode; border?: string; style?: React.CSSProperties }> = ({ x, y, w, h, children, border = EDGE, style }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width: w,
      height: h,
      borderRadius: 18,
      background: PANEL,
      border: `3px solid ${border}`,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      ...style,
    }}
  >
    {children}
  </div>
);
const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; k?: number; colour?: string }> = ({ x1, y1, x2, y2, k = 1, colour = "#4A4D57" }) => (
  <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
    <line x1={x1} y1={y1} x2={lerp(x1, x2, k)} y2={lerp(y1, y2, k)} stroke={colour} strokeWidth={4} strokeLinecap="round" />
    {k > 0.95 ? (
      <polygon
        points={(() => {
          const a = Math.atan2(y2 - y1, x2 - x1);
          const p = (r: number, d: number) => `${x2 - 18 * Math.cos(a + d)},${y2 - 18 * Math.sin(a + d)}`;
          return `${x2},${y2} ${p(18, 0.45)} ${p(18, -0.45)}`;
        })()}
        fill={colour}
      />
    ) : null}
  </svg>
);
const Big: React.FC<{ y: number; children: ReactNode; colour?: string; size?: number; opacity?: number }> = ({ y, children, colour = INK, size = 84, opacity = 1 }) => (
  <div style={{ position: "absolute", left: 96, width: 888, top: y, textAlign: "center", fontSize: size, fontWeight: 800, letterSpacing: "-0.04em", color: colour, opacity, whiteSpace: "nowrap" }}>
    {children}
  </div>
);
const Note: React.FC<{ y: number; children: ReactNode; opacity?: number }> = ({ y, children, opacity = 1 }) => (
  <div style={{ position: "absolute", left: 96, width: 888, top: y, textAlign: "center", ...MONO, fontSize: 28, color: DIM, opacity, whiteSpace: "nowrap" }}>{children}</div>
);

// 1 and 2: the hash and the clash ---------------------------------------------------

const Digest: React.FC<{ hex: string; y: number; lit: number; clash: number }> = ({ hex, y, lit, clash }) => (
  <div style={{ position: "absolute", left: 96, width: 888, top: y, textAlign: "center", ...MONO, fontSize: 40, whiteSpace: "nowrap" }}>
    <span
      style={{
        color: clash > 0.5 ? ACCENT : INK,
        fontWeight: 700,
        background: `rgba(${clash > 0.5 ? "255,122,51" : "242,242,244"},${0.16 * lit})`,
        boxShadow: lit > 0.01 ? `0 0 0 3px rgba(${clash > 0.5 ? "255,122,51" : "242,242,244"},${0.8 * lit})` : undefined,
        borderRadius: 8,
        padding: "0 6px",
      }}
    >
      {hex.slice(0, 7)}
    </span>
    <span style={{ color: "#5A5C64" }}>{hex.slice(7)}</span>
  </div>
);

const Hash: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, [SCENES.hash[0], SCENES.clash[1]]);
  if (k <= 0) return null;
  const second = rise(t, B.two - 0.1, 0.4);
  const clash = rise(t, B.same, 0.3);
  const numbers = t >= B.hashed - 0.2;
  const lit = rise(t, B.first2 - 0.2, 0.3);
  const codeIn = pop(t, B.first2 + 0.4, 0.4);
  return (
    <div style={{ opacity: k }}>
      <Box x={96} y={430} w={888} h={64} style={{ ...MONO, fontSize: 28, color: INK }}>
        {shortPath(first.url_a)}
      </Box>
      <Box x={96} y={510} w={888} h={64} border={clash > 0.5 ? ACCENT : EDGE} style={{ ...MONO, fontSize: 28, color: INK, opacity: second }}>
        {shortPath(first.url_b)}
      </Box>
      <Arrow x1={540} y1={590} x2={540} y2={640} k={rise(t, B.md5 - 0.3, 0.4)} />
      <Box x={400} y={650} w={280} h={96} style={{ ...MONO, fontSize: 44, fontWeight: 800, color: INK, opacity: rise(t, B.md5 - 0.3, 0.3) }}>
        MD5
      </Box>
      <Arrow x1={540} y1={756} x2={540} y2={790} k={rise(t, B.md5 + 0.3, 0.4)} />
      <div style={{ opacity: rise(t, B.md5 + 0.4, 0.3) }}>
        <Digest hex={first.md5_a} y={800} lit={lit} clash={clash} />
      </div>
      <div style={{ opacity: second }}>
        <Digest hex={first.md5_b} y={858} lit={second} clash={clash} />
      </div>
      {/* Before her answer: what a shortener does, a long URL in, a short code out. */}
      <Arrow x1={540} y1={510} x2={540} y2={930} k={1} colour={`rgba(74,77,87,${1 - rise(t, B.md5 - 0.5, 0.3)})`} />
      <div
        style={{
          position: "absolute",
          left: 96,
          width: 888,
          top: 950,
          textAlign: "center",
          ...MONO,
          fontSize: 60,
          fontWeight: 800,
          color: "#4A4D57",
          opacity: 1 - codeIn,
        }}
      >
        sho.rt/???????
      </div>
      {/* The short code. */}
      <div
        style={{
          position: "absolute",
          left: 96,
          width: 888,
          top: 950,
          textAlign: "center",
          ...MONO,
          fontSize: 60,
          fontWeight: 800,
          color: clash > 0.5 ? ACCENT : INK,
          opacity: codeIn * (numbers ? 1 - rise(t, B.hashed - 0.2, 0.3) : 1),
          transform: `scale(${0.7 + 0.3 * codeIn})`,
        }}
      >
        sho.rt/{first.md5_a.slice(0, 7)}
        {clash > 0.5 ? <span style={{ fontSize: 30, marginLeft: 16, color: ACCENT }}>×2</span> : null}
      </div>
      {numbers ? (
        <>
          <Big y={945} size={64} opacity={rise(t, B.clash - 0.1, 0.4)}>
            first clash: link {n(first.at_link)}
          </Big>
          <Big y={1040} size={84} colour={ACCENT} opacity={rise(t, B.n184 - 0.1, 0.4)}>
            {n(run.hash7.collisions)}
          </Big>
          <Note y={1140} opacity={rise(t, B.n184 + 0.2, 0.4)}>
            of {n(run.conditions.links)} links clashed
          </Note>
        </>
      ) : null}
    </div>
  );
};

// 3: the counter ---------------------------------------------------------------------

const B62 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
const base62 = (v: number) => {
  let s = "";
  do {
    s = B62[v % 62] + s;
    v = Math.floor(v / 62);
  } while (v > 0);
  return s;
};

const Counter: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.counter);
  if (k <= 0) return null;
  // The counter climbs from 1 to 100,000,000 while she describes it.
  const climb = interpolate(t, [B.counter6, B.base + 0.6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const value = climb < 1 ? Math.max(1, Math.round(Math.pow(10, 8 * climb))) : run.conditions.per_month;
  const space = rise(t, B.seventh - 0.2, 0.4);
  const years = rise(t, B.years - 0.6, 0.4);
  return (
    <div style={{ opacity: k }}>
      <Note y={440}>link number</Note>
      <Big y={486} size={92}>{n(value)}</Big>
      <Arrow x1={540} y1={600} x2={540} y2={650} k={rise(t, B.base - 0.2, 0.3)} />
      <Note y={612} opacity={0}>
        base 62
      </Note>
      <div style={{ position: "absolute", left: 96, width: 888, top: 660, textAlign: "center", ...MONO, fontSize: 92, fontWeight: 800, color: INK, opacity: rise(t, B.base - 0.1, 0.3) }}>
        sho.rt/{climb < 1 ? base62(value) : run.counter.code_for_100m}
      </div>
      <Note y={780} opacity={rise(t, B.base, 0.4) * (1 - space)}>
        0-9 a-z A-Z: 62 symbols a character
      </Note>
      <Big y={860} size={60} opacity={space}>
        62⁷ = {n(run.counter.codes_7_chars)}
      </Big>
      <Note y={950} opacity={space}>
        seven-character codes
      </Note>
      <Big y={1030} size={96} opacity={years}>
        {n(run.counter.years_at_100m_a_month)} years
      </Big>
      <Note y={1140} opacity={years}>
        at {n(run.conditions.per_month)} links a month
      </Note>
    </div>
  );
};

// 4: one database, then blocks --------------------------------------------------------

const SERVERS = [230, 540, 850];
const DB: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.db);
  if (k <= 0) return null;
  const down = rise(t, B.down - 0.1, 0.3);
  const blocks = rise(t, B.block - 0.2, 0.4);
  const dots: ReactNode[] = [];
  // Before the blocks, every new link sends a request down to the database.
  for (let s = SCENES.db[0]; s < t; s += 0.25) {
    const i = Math.round((s - SCENES.db[0]) / 0.25) % 3;
    const p = (t - s) / 0.9;
    if (p >= 1 || s >= B.block) continue;
    const blocked = s >= B.down - 0.2;
    const y = lerp(660, blocked ? 800 : 850, p);
    dots.push(<div key={s} style={{ position: "absolute", left: lerp(SERVERS[i], 540, p) - 9, top: y - 9, width: 18, height: 18, borderRadius: 9, background: blocked ? ACCENT : INK }} />);
  }
  return (
    <div style={{ opacity: k }}>
      {SERVERS.map((x, i) => (
        <Box key={x} x={x - 140} y={460} w={280} h={190} style={{ flexDirection: "column", gap: 10 }}>
          <div style={{ ...MONO, fontSize: 30, color: DIM }}>server {i + 1}</div>
          <div style={{ ...MONO, fontSize: 28, color: INK, opacity: blocks, textAlign: "center", lineHeight: 1.3 }}>
            {n(i * run.blocks.block + 1)}
            <br />
            to {n((i + 1) * run.blocks.block)}
          </div>
        </Box>
      ))}
      {dots}
      <Box x={540 - 200} y={860} w={400} h={150} border={down > 0.5 && blocks < 0.5 ? ACCENT : EDGE} style={{ flexDirection: "column" }}>
        <div style={{ ...MONO, fontSize: 30, color: DIM }}>database</div>
        <div style={{ ...MONO, fontSize: 42, fontWeight: 800, color: down > 0.5 && blocks < 0.5 ? ACCENT : INK }}>{down > 0.5 && blocks < 0.5 ? "down" : "next number"}</div>
      </Box>
      <Big y={1040} size={60} opacity={blocks * rise(t, B.hundred10 - 0.3, 0.4)}>
        {n(run.blocks.db_calls_a_month_with_blocks)} calls a month
      </Big>
      <Note y={1124} opacity={blocks * rise(t, B.hundred10 + 0.6, 0.4)}>
        not {n(run.blocks.db_calls_a_month_per_link)}
      </Note>
    </div>
  );
};

// 5: 301 against 302 -------------------------------------------------------------------

const CLICKS = [0.0, 1.4, 2.8];
const Lane: React.FC<{ x: number; t: number; code: string; cached: boolean; at: number }> = ({ x, t, code, cached, at }) => {
  const counted = CLICKS.filter((c, i) => t >= at + c + 0.5 && (!cached || i === 0)).length;
  const dots = CLICKS.map((c, i) => {
    const p = (t - (at + c)) / 0.9;
    if (p < 0 || p >= 1) return null;
    const via = !cached || i === 0;
    // Through our server, or straight from the browser's memory to the long page.
    const pts: Array<[number, number]> = via ? [[x, 590], [x, 790], [x, 990]] : [[x, 590], [x - 175, 790], [x, 990]];
    const f = p * 2;
    const j = Math.min(1, Math.floor(f));
    const u = f - j;
    const px = lerp(pts[j][0], pts[j + 1][0], u);
    const py = lerp(pts[j][1], pts[j + 1][1], u);
    return <div key={i} style={{ position: "absolute", left: px - 10, top: py - 10, width: 20, height: 20, borderRadius: 10, background: via ? INK : ACCENT }} />;
  });
  return (
    <>
      <div style={{ position: "absolute", left: x - 200, width: 400, top: 430, textAlign: "center", ...MONO, fontSize: 60, fontWeight: 800, color: INK }}>{code}</div>
      <Box x={x - 165} y={530} w={330} h={90} style={{ ...MONO, fontSize: 30, color: DIM }}>
        browser
      </Box>
      <Box x={x - 165} y={735} w={330} h={110} style={{ ...MONO, fontSize: 30, color: DIM, flexDirection: "column" }}>
        <div>our server</div>
        <div style={{ color: INK, fontWeight: 800, fontSize: 36 }}>clicks: {counted}</div>
      </Box>
      <Box x={x - 165} y={950} w={330} h={90} style={{ ...MONO, fontSize: 30, color: DIM }}>
        long page
      </Box>
      {dots}
      {cached ? (
        <div style={{ position: "absolute", left: x - 200, width: 400, top: 1060, textAlign: "center", ...MONO, fontSize: 28, color: ACCENT, opacity: rise(t, at + 1.4, 0.3), whiteSpace: "nowrap" }}>
          browser remembers it
        </div>
      ) : null}
    </>
  );
};

const Redirect: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.redirect);
  if (k <= 0) return null;
  const at = B.cached - 0.4;
  return (
    <div style={{ opacity: k }}>
      <Lane x={300} t={t} code="301" cached at={at} />
      <Lane x={780} t={t} code="302" cached={false} at={at} />
      <Note y={1130} opacity={rise(t, B.never, 0.4)}>
        three clicks each
      </Note>
    </div>
  );
};

// 6: the design ------------------------------------------------------------------------

const Design: React.FC<{ t: number }> = ({ t }) => {
  const k = on(t, SCENES.design);
  if (k <= 0) return null;
  const rows: Array<[string, string]> = [
    ["code", `counter, base 62 (${run.counter.code_for_100m})`],
    ["IDs", "a block of 1,000,000 each"],
    ["redirect", "302, every click counted"],
  ];
  return (
    <div style={{ opacity: k }}>
      {rows.map(([a, b], i) => (
        <div key={a} style={{ position: "absolute", left: 96, width: 888, top: 520 + i * 150, display: "flex", gap: 24, alignItems: "baseline", opacity: rise(t, SCENES.design[0] + 0.2 + 0.35 * i, 0.4) }}>
          <span style={{ ...MONO, fontSize: 30, color: DIM, width: 150, flex: "0 0 150px" }}>{a}</span>
          <span style={{ fontSize: 42, fontWeight: 800, color: INK, letterSpacing: "-0.02em", whiteSpace: "nowrap" }}>{b}</span>
        </div>
      ))}
    </div>
  );
};

export const Board: React.FC<{ t: number }> = ({ t }) => (
  <>
    <Hash t={t} />
    <Counter t={t} />
    <DB t={t} />
    <Redirect t={t} />
    <Design t={t} />
  </>
);

/** The question stays up all the way through, with a dot for each follow-up. */
export const Head: React.FC<{ t: number }> = ({ t }) => {
  const round = [SCENES.clash[0], SCENES.counter[0], SCENES.db[0], SCENES.redirect[0]].filter((a) => t >= a).length;
  return (
    <>
      <div style={{ position: "absolute", top: 248, left: 96, width: 888, fontSize: 80, fontWeight: 800, letterSpacing: "-0.05em", lineHeight: 1, color: INK, whiteSpace: "nowrap" }}>
        Design a URL shortener
      </div>
      <div style={{ position: "absolute", top: 352, left: 96, display: "flex", gap: 12, alignItems: "center", ...MONO, fontSize: 24, color: DIM }}>
        <span>100M links a month</span>
        <span style={{ marginLeft: 12 }}>follow-up</span>
        {[1, 2, 3, 4].map((i) => (
          <span key={i} style={{ width: 16, height: 16, borderRadius: 8, background: i <= round ? INK : "#3A3B42", transform: `scale(${i === round ? 1 + 0.4 * (1 - rise(t, [SCENES.clash[0], SCENES.counter[0], SCENES.db[0], SCENES.redirect[0]][i - 1], 0.4)) : 1})` }} />
        ))}
      </div>
    </>
  );
};
