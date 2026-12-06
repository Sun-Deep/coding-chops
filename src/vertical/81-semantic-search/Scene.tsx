import type { CSSProperties, ReactNode } from "react";
import { Easing, interpolate } from "remotion";
import run from "../../../curriculum/vertical/81-semantic-search/runs/search-01.json";
import { theme } from "../../shared/brand/theme";
import { ACCENT } from "../../shared/vertical/palette";
import { S, wordAt } from "./lines";
import paced from "./paced.json";

/**
 * The picture for VR81, the semantic search interview. The hero object is the
 * help center's search box and its results, at the top the whole way through,
 * so a "your turn" stop never hides what is being asked about. Below it, one
 * picture per step:
 *
 * 1. the article we have, which shares no words with the complaint;
 * 2. the two embeddings, 384 real numbers each, drawn as strips;
 * 3. the angle between them, cos = 0.351;
 * 4. (top) a million vectors, scanned one by one: 244 ms; an index checks a few;
 * 5. how the tokenizer splits E1042 and E1024;
 * 6. keyword, vectors and hybrid against both searches.
 *
 * Orange is what goes wrong: no shared words, the wrong top result, a miss.
 * Every score and time is from `runs/search-01.json`.
 *
 * Layout: mark 190, headline 248, round row 352, search 420 to 808, the
 * lower picture and the stops 830 to 1290, captions on the baseline 1460.
 */

const P = paced as { end: number; freezes: Array<{ after: number; at: number }> };
export const END = P.end;
const W = (word: string, after: number) => wordAt(word, after);
const FREEZES = P.freezes.map((f) => f.at);

export const B = {
  types: W("types", S(1)),
  twice1: W("twice", S(1)),
  zero: W("zero", S(1)),
  duplicate1: W("duplicate", S(1)),
  took2: W("took", S(2)),
  money2: W("money", S(2)),
  twice2: W("twice", S(2)),
  embedding2: W("embedding", S(2)),
  similar2: W("similar", S(2)),
  closest2: W("closest", S(2)),
  close3: S(3),
  angle4: W("angle", S(4)),
  scored4: W("scored", S(4)),
  highest4: W("highest", S(4)),
  million5: W("million", S(5)),
  every5: W("every", S(5)),
  quarter6: W("quarter", S(6)),
  approximate6: W("approximate", S(6)),
  small6: W("small", S(6)),
  error7: W("error", S(7)),
  code7: W("e1042", S(7)),
  wrong8: W("wrong", S(8)),
  pieces8: W("pieces", S(8)),
  e1024: W("e1024", S(8)),
  third8: W("third", S(8)),
  keyword9: W("keyword", S(9)),
  vector9: W("vector", S(9)),
  merge9: W("merge", S(9)),
  exact9: W("exact", S(9)),
  meaning9: W("meaning", S(9)),
  verdict: S(10),
  embeddings10: W("embeddings", S(10)),
  break10: W("break", S(10)),
};

const OUT = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.16, 1, 0.3, 1) } as const;
const BACK = { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.34, 1.45, 0.64, 1) } as const;
export const rise = (t: number, a: number, len = 0.3) => interpolate(t, [a, a + len], [0, 1], OUT);
const pop = (t: number, a: number, len = 0.35) => interpolate(t, [a, a + len], [0, 1], BACK);
const pulse = (t: number, a: number, len = 0.7) => (t < a || t > a + len ? 0 : Math.sin((Math.PI * (t - a)) / len));
const window_ = (t: number, a: number, b: number) => rise(t, a, 0.3) * (1 - rise(t, b - 0.3, 0.3));

export const INK = "#F2F2F4";
export const DIM = "#8B8B93";
const PANEL = "#15171D";
const EDGE = "#2A2C34";
const PANE = "#0E0F13";
export const MONO: CSSProperties = { fontFamily: theme.monoFamily, fontVariantLigatures: "none", fontFeatureSettings: '"liga" 0, "calt" 0' };
const n = (v: number) => v.toLocaleString("en-US");

type Hit = { id: string; title: string; score: number };
const R = run.results as Record<string, { tokens: string[]; keyword: { matched: number; top: Hit[] }; semantic: { top: Hit[] }; hybrid: { top: Hit[] } }>;
const MONEY = "you took my money twice";
const CODE = "E1042";
const money = R[MONEY];
const code = R[CODE];

const Label: React.FC<{ x: number; y: number; w?: number; children: ReactNode; colour?: string; size?: number; opacity?: number; align?: "left" | "center" | "right"; bold?: boolean }> = ({
  x,
  y,
  w = 300,
  children,
  colour = DIM,
  size = 26,
  opacity = 1,
  align = "center",
  bold,
}) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, textAlign: align, ...MONO, fontSize: size, fontWeight: bold ? 800 : 400, color: colour, opacity, whiteSpace: "nowrap" }}>
    {children}
  </div>
);

// The search box and its results --------------------------------------------------------

const SEARCH = [-1, S(5) - 0.2, S(7) - 0.25, 999];
const searchOn = (t: number) => (t < SEARCH[1] ? 1 - rise(t, SEARCH[1] - 0.3, 0.3) : rise(t, SEARCH[2], 0.3));

/** What the box holds at `t`, how much of it is typed, and which words are struck. */
const typed = (t: number) => {
  // The complaint and its empty result are up from frame 0: the problem first.
  if (t < SEARCH[2]) return { text: MONEY, shown: MONEY.length };
  const n2 = Math.round(interpolate(t, [B.code7 - 0.2, B.code7 + 0.4], [0, CODE.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  return { text: CODE, shown: n2 };
};

const struck: Array<[string, number]> = [
  ["took", B.took2],
  ["money", B.money2],
  ["twice", B.twice2],
];

type ResultState = { label: string; rows: Array<Hit & { mark?: "wrong" | "right" }>; empty?: boolean; at: number };
const resultsAt = (t: number): ResultState | null => {
  if (t < B.scored4) return { label: "keyword search", rows: [], empty: true, at: -1 };
  if (t < SEARCH[2]) return { label: "vector search", rows: money.semantic.top.map((h, i) => ({ ...h, mark: i === 0 ? ("right" as const) : undefined })), at: B.scored4 };
  if (t < B.wrong8 + 0.5) return null;
  if (t < B.merge9)
    return {
      label: "vector search",
      rows: code.semantic.top.map((h) => ({ ...h, mark: h.id === "e1042" ? ("right" as const) : h.id === code.semantic.top[0].id ? ("wrong" as const) : undefined })),
      at: B.wrong8 + 0.5,
    };
  return { label: "hybrid search", rows: code.hybrid.top.map((h, i) => ({ ...h, score: NaN, mark: i === 0 ? ("right" as const) : undefined })), at: B.merge9 };
};

const Search: React.FC<{ t: number }> = ({ t }) => {
  const k = searchOn(t);
  if (k <= 0) return null;
  const { text, shown } = typed(t);
  const res = resultsAt(t);
  const caret = shown < text.length || Math.floor(t * 2.2) % 2 === 0;
  // The typed words, with the three the article never uses struck through as he names them.
  const parts = text.slice(0, shown).split(/(\s+)/);
  return (
    <div style={{ opacity: k }}>
      <div
        style={{
          position: "absolute",
          left: 96,
          top: 420,
          width: 834,
          height: 96,
          borderRadius: 48,
          background: PANE,
          border: `3px solid #3A3D47`,
          display: "flex",
          alignItems: "center",
          paddingLeft: 34,
          gap: 22,
        }}
      >
        <svg width={34} height={34} viewBox="0 0 34 34">
          <circle cx={14} cy={14} r={10} stroke={DIM} strokeWidth={4} fill="none" />
          <line x1={22} y1={22} x2={31} y2={31} stroke={DIM} strokeWidth={4} strokeLinecap="round" />
        </svg>
        <span style={{ fontSize: 42, fontWeight: 600, color: INK, whiteSpace: "pre" }}>
          {parts.map((p, i) => {
            const hit = struck.find(([w]) => w === p);
            const on = hit && t >= hit[1] && t < SEARCH[1];
            return (
              <span key={i} style={{ color: on ? ACCENT : INK, textDecoration: on ? "line-through" : undefined, textDecorationThickness: 4 }}>
                {p}
              </span>
            );
          })}
          {caret ? <span style={{ display: "inline-block", width: 3, height: 44, background: INK, verticalAlign: "middle", marginLeft: 2 }} /> : null}
        </span>
      </div>
      {res ? (
        <div style={{ opacity: rise(t, res.at, 0.3) }}>
          <Label x={120} y={536} w={700} align="left" size={26}>
            {res.label}
          </Label>
          {res.empty ? (
            <div style={{ position: "absolute", left: 96, top: 590, width: 834, textAlign: "center", fontSize: 64, fontWeight: 800, color: ACCENT, transform: `scale(${0.8 + 0.2 * pop(t, res.at, 0.4)})` }}>
              0 results
            </div>
          ) : (
            res.rows.map((r, i) => (
              <div
                key={r.id}
                style={{
                  position: "absolute",
                  left: 96,
                  top: 580 + i * 76,
                  width: 834,
                  height: 66,
                  borderRadius: 16,
                  background: i === 0 ? "#1C1F27" : PANEL,
                  border: `3px solid ${r.mark === "wrong" ? ACCENT : r.mark === "right" ? INK : EDGE}`,
                  display: "flex",
                  alignItems: "center",
                  padding: "0 24px",
                  gap: 18,
                  opacity: rise(t, res.at + 0.1 * i, 0.3),
                  transform: `translateY(${(1 - rise(t, res.at + 0.1 * i, 0.3)) * 16}px)`,
                }}
              >
                <span style={{ ...MONO, fontSize: 26, color: DIM, width: 26 }}>{i + 1}</span>
                <span style={{ fontSize: 36, fontWeight: 700, color: r.mark === "wrong" ? ACCENT : INK, whiteSpace: "nowrap" }}>{r.title}</span>
                <span style={{ marginLeft: "auto", ...MONO, fontSize: 32, fontWeight: 800, color: r.mark === "wrong" ? ACCENT : INK }}>
                  {Number.isNaN(r.score) ? (i === 0 ? "✓" : "") : r.score.toFixed(3)}
                </span>
              </div>
            ))
          )}
        </div>
      ) : null}
    </div>
  );
};

// A million vectors, at the top for stems 5 and 6 ------------------------------------------

const COLS = 46;
const ROWS = 12;
/** The few dots an index visits, in order: a walk across the field toward the answer. */
const HOPS: Array<[number, number]> = [
  [3, 2],
  [12, 7],
  [21, 4],
  [29, 9],
  [36, 6],
  [40, 8],
];
const Field: React.FC<{ t: number }> = ({ t }) => {
  const k = window_(t, SEARCH[1], SEARCH[2] + 0.1);
  if (k <= 0) return null;
  const X0 = 120;
  const Y0 = 470;
  const DX = 17.6;
  const DY = 22;
  // The scan: a line across every dot, again and again, until the time lands.
  const scanning = t >= B.million5 && t < B.approximate6 + 0.9;
  const scanX = scanning ? ((t - B.million5) % 1.2) / 1.2 : -1;
  const indexK = rise(t, B.small6 - 0.2, 0.4);
  const hopsShown = Math.floor(interpolate(t, [B.small6 - 0.2, B.small6 + 1.0], [0, HOPS.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const dots: ReactNode[] = [];
  for (let r = 0; r < ROWS; r++)
    for (let c = 0; c < COLS; c++) {
      const x = X0 + c * DX;
      const y = Y0 + r * DY;
      const lit = scanning && x < X0 + scanX * COLS * DX;
      dots.push(<circle key={`${r}-${c}`} cx={x} cy={y} r={4.2} fill={lit ? "#9A9CA6" : "#3A3D47"} opacity={1 - 0.6 * indexK} />);
    }
  const hop = HOPS.slice(0, hopsShown).map(([c, r]) => [X0 + c * DX, Y0 + r * DY] as const);
  return (
    <div style={{ opacity: k }}>
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        {dots}
        {scanning ? <line x1={X0 + scanX * COLS * DX} y1={Y0 - 14} x2={X0 + scanX * COLS * DX} y2={Y0 + ROWS * DY} stroke={INK} strokeWidth={4} /> : null}
        {hop.map(([x, y], i) => (i > 0 ? <line key={`h${i}`} x1={hop[i - 1][0]} y1={hop[i - 1][1]} x2={x} y2={y} stroke={INK} strokeWidth={4} /> : null))}
        {hop.map(([x, y], i) => (
          <circle key={`c${i}`} cx={x} cy={y} r={10} fill={INK} />
        ))}
      </svg>
      <div style={{ position: "absolute", left: 96, top: 420, width: 834, display: "flex", alignItems: "baseline", gap: 16, ...MONO }}>
        <span style={{ fontSize: 34, fontWeight: 800, color: INK }}>{n(run.brute.vectors)}</span>
        <span style={{ fontSize: 26, color: DIM }}>vectors, 384 numbers each</span>
      </div>
      <div style={{ position: "absolute", left: 96, top: 742, width: 834, display: "flex", alignItems: "baseline", gap: 16, ...MONO, opacity: rise(t, B.quarter6 - 0.1, 0.35) }}>
        <span style={{ fontSize: 26, color: DIM }}>every vector:</span>
        <span style={{ fontSize: 46, fontWeight: 800, color: ACCENT }}>{`${Math.round(run.brute.ms_median)} ms`}</span>
        <span style={{ fontSize: 26, color: DIM }}>a search, one core</span>
      </div>
    </div>
  );
};

// The lower pictures --------------------------------------------------------------------

const LOW = 860;

/** 1: the article we have, and the three words it never uses. */
const Article: React.FC<{ t: number }> = ({ t }) => {
  const k = t < 0.3 ? 1 : window_(t, -1, FREEZES[0] + 0.1);
  if (k <= 0) return null;
  const a = { title: "Duplicate payment refunds", body: "If the same purchase shows up two times on your bank statement, we return the extra payment automatically within five business days." };
  return (
    <div style={{ opacity: k }}>
      <Label x={96} y={LOW} w={400} align="left" size={26}>
        the article we have
      </Label>
      <div style={{ position: "absolute", left: 96, top: LOW + 44, width: 834, borderRadius: 22, background: PANEL, border: `3px solid ${EDGE}`, padding: "26px 30px" }}>
        <div style={{ fontSize: 44, fontWeight: 800, color: INK, letterSpacing: "-0.02em" }}>{a.title}</div>
        <div style={{ fontSize: 30, color: "#B4B6BE", marginTop: 12, lineHeight: 1.35 }}>{a.body}</div>
      </div>
    </div>
  );
};

/** 2: the two embeddings, 384 numbers each, as strips. */
const Strip: React.FC<{ v: number[]; y: number; k: number }> = ({ v, y, k }) => {
  const max = Math.max(...v.map(Math.abs));
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
      {v.map((x, i) => {
        const h = (Math.abs(x) / max) * 46;
        const show = i / v.length <= k;
        return show ? <rect key={i} x={120 + i * 2} y={x >= 0 ? y + 50 - h : y + 50} width={1.6} height={Math.max(1, h)} fill={INK} opacity={0.4 + 0.6 * (Math.abs(x) / max)} /> : null;
      })}
      <line x1={118} y1={y + 50} x2={890} y2={y + 50} stroke="#3A3D47" strokeWidth={2} />
    </svg>
  );
};
const Vectors: React.FC<{ t: number }> = ({ t }) => {
  const start = B.embedding2 + 0.9;
  const k = window_(t, start, B.close3 + 0.2);
  if (k <= 0) return null;
  const q = run.drawn.query as number[];
  const a = run.drawn.article as number[];
  return (
    <div style={{ opacity: k }}>
      <Label x={96} y={LOW} w={834} align="left" size={28} colour={INK}>
        “you took my money twice”
      </Label>
      <Strip v={q} y={LOW + 40} k={interpolate(t, [start, start + 0.8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      <Label x={96} y={LOW + 170} w={834} align="left" size={28} colour={INK}>
        Duplicate payment refunds
      </Label>
      <Strip v={a} y={LOW + 210} k={interpolate(t, [start + 0.4, start + 1.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      <Label x={96} y={LOW + 340} w={834} size={26} opacity={rise(t, B.similar2, 0.4)}>
        384 numbers each, from the model
      </Label>
    </div>
  );
};

/** 3: the angle between them. */
const Angle: React.FC<{ t: number }> = ({ t }) => {
  const k = window_(t, B.close3 + 0.1, SEARCH[1]);
  if (k <= 0) return null;
  const cos = money.semantic.top[0].score;
  const theta = Math.acos(cos);
  const O = [230, 1240] as const;
  const L = 360;
  const grow = rise(t, B.angle4 - 0.3, 0.6);
  const th = theta * grow;
  const qEnd = [O[0] + L, O[1]] as const;
  const aEnd = [O[0] + L * Math.cos(th), O[1] - L * Math.sin(th)] as const;
  const arc = (r: number) => `M ${O[0] + r} ${O[1]} A ${r} ${r} 0 0 0 ${O[0] + r * Math.cos(th)} ${O[1] - r * Math.sin(th)}`;
  return (
    <div style={{ opacity: k }}>
      <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
        <line x1={O[0]} y1={O[1]} x2={qEnd[0]} y2={qEnd[1]} stroke={INK} strokeWidth={8} strokeLinecap="round" />
        <line x1={O[0]} y1={O[1]} x2={aEnd[0]} y2={aEnd[1]} stroke={INK} strokeWidth={8} strokeLinecap="round" />
        <path d={arc(110)} stroke={DIM} strokeWidth={4} fill="none" />
      </svg>
      <Label x={qEnd[0] + 18} y={qEnd[1] - 22} w={300} align="left" size={26} colour={INK}>
        query
      </Label>
      <Label x={aEnd[0] + 18} y={aEnd[1] - 22} w={300} align="left" size={26} colour={INK} opacity={grow}>
        duplicate payments
      </Label>
      <div style={{ position: "absolute", left: 560, top: 1010, width: 360, textAlign: "left", ...MONO, opacity: rise(t, B.scored4, 0.35) }}>
        <div style={{ fontSize: 28, color: DIM }}>cosine</div>
        <div style={{ fontSize: 72, fontWeight: 800, color: INK }}>{cos.toFixed(3)}</div>
        <div style={{ fontSize: 26, color: DIM, opacity: rise(t, B.highest4, 0.3) }}>{`best of ${run.conditions.articles}`}</div>
      </div>
    </div>
  );
};

/** 5: how the tokenizer cuts the two codes. */
const Tokens: React.FC<{ t: number }> = ({ t }) => {
  const k = window_(t, B.pieces8 - 0.2, B.keyword9 - 0.1);
  if (k <= 0) return null;
  const a = code.tokens;
  const b = run.tokens_e1024 as string[];
  const row = (label: string, toks: string[], y: number, at: number, wrong: boolean) => (
    <div style={{ position: "absolute", left: 96, top: y, width: 834, display: "flex", alignItems: "center", gap: 16, opacity: rise(t, at, 0.3) }}>
      <span style={{ ...MONO, fontSize: 40, fontWeight: 800, color: wrong ? ACCENT : INK, width: 190 }}>{label}</span>
      <span style={{ fontSize: 40, color: DIM, marginRight: 8 }}>→</span>
      {toks.map((p, i) => {
        const same = a[i] === b[i];
        return (
          <span
            key={i}
            style={{
              ...MONO,
              fontSize: 40,
              fontWeight: 800,
              padding: "10px 18px",
              borderRadius: 14,
              border: `4px solid ${same ? INK : "#3A3D47"}`,
              color: same ? INK : DIM,
              transform: `scale(${0.7 + 0.3 * pop(t, at + 0.12 * i, 0.35)})`,
            }}
          >
            {p}
          </span>
        );
      })}
    </div>
  );
  return (
    <div style={{ opacity: k }}>
      {row("E1042", a, LOW + 20, B.pieces8, false)}
      {row("E1024", b, LOW + 150, B.e1024 - 0.1, true)}
      <Label x={96} y={LOW + 290} w={834} size={28} colour={INK} opacity={rise(t, B.e1024 + 0.3, 0.35)}>
        two of three pieces the same
      </Label>
    </div>
  );
};

/** 6: keyword, vectors and hybrid against both searches. */
const Table: React.FC<{ t: number }> = ({ t }) => {
  const k = rise(t, B.keyword9 - 0.1, 0.35);
  if (k <= 0) return null;
  const COLX = [96, 420, 590, 760];
  const cols = [
    { name: "keyword", at: B.keyword9 },
    { name: "vectors", at: B.vector9 },
    { name: "hybrid", at: B.merge9 },
  ];
  const rows = [
    { q: "money twice", cells: [money.keyword.matched > 0 && money.keyword.top[0].id === "dup-payment", money.semantic.top[0].id === "dup-payment", money.hybrid.top[0].id === "dup-payment"] },
    { q: "E1042", cells: [code.keyword.top[0].id === "e1042", code.semantic.top[0].id === "e1042", code.hybrid.top[0].id === "e1042"] },
  ];
  const lit = rise(t, B.embeddings10, 0.4);
  return (
    <div style={{ opacity: k }}>
      <div
        style={{
          position: "absolute",
          left: COLX[3] - 14,
          top: LOW - 14,
          width: 184,
          height: 330,
          borderRadius: 20,
          border: `4px solid rgba(242,242,244,${0.25 + 0.75 * Math.max(rise(t, B.merge9, 0.3) * 0.5, lit)})`,
        }}
      />
      {cols.map((c, i) => (
        <Label key={c.name} x={COLX[i + 1]} y={LOW + 10} w={156} size={28} colour={INK} bold opacity={rise(t, c.at, 0.3)}>
          {c.name}
        </Label>
      ))}
      {rows.map((r, j) => (
        <div key={r.q}>
          <Label x={COLX[0]} y={LOW + 110 + j * 110} w={300} align="left" size={32} colour={INK}>
            {r.q}
          </Label>
          {r.cells.map((ok, i) => (
            <div
              key={i}
              style={{
                position: "absolute",
                left: COLX[i + 1],
                top: LOW + 88 + j * 110,
                width: 156,
                textAlign: "center",
                fontSize: 64,
                fontWeight: 800,
                color: ok ? INK : ACCENT,
                opacity: rise(t, cols[i].at + 0.15 * j, 0.3),
                transform: `scale(${0.6 + 0.4 * pop(t, cols[i].at + 0.15 * j, 0.4)})`,
              }}
            >
              {ok ? "✓" : "✗"}
            </div>
          ))}
        </div>
      ))}
    </div>
  );
};

// Your turn ---------------------------------------------------------------------------

type Turn = { at: number; question: string; chips: string[]; right: number; reveal: number; away: number };
const TURNS: Turn[] = [
  { at: FREEZES[0], question: "How would you find it?", chips: ["a synonym list", "embeddings", "spell check"], right: 1, reveal: B.embedding2, away: B.embedding2 + 0.8 },
  { at: FREEZES[1], question: "Check every vector?", chips: ["yes, it's fast enough", "an approximate index", "cache every search"], right: 1, reveal: B.approximate6, away: B.approximate6 + 0.8 },
  { at: FREEZES[2], question: "What comes back for E1042?", chips: ["the E1042 article", "a similar-looking code", "nothing at all"], right: 1, reveal: B.wrong8, away: B.wrong8 + 0.6 },
];
export const TURN_TIMES = TURNS.map((x) => ({ at: x.at, reveal: x.reveal }));
export const FREEZE_LEN = 2.9;

const PotatoMark: React.FC = () => (
  <svg width={40} height={42} viewBox="0 0 124 128">
    <path d="M60 14 C92 10 116 34 118 66 C120 100 96 122 62 122 C28 122 6 102 6 70 C6 38 28 18 60 14 Z" fill="#B88A55" stroke="#3A3D47" strokeWidth={8} />
    <circle cx={42} cy={64} r={9} fill="#07070B" />
    <circle cx={82} cy={64} r={9} fill="#07070B" />
  </svg>
);

const turnUp = (t: number) => TURNS.find((x) => t >= x.at - 0.05 && t < x.away + 0.4);
const YourTurn: React.FC<{ t: number }> = ({ t }) => {
  const turn = turnUp(t);
  if (!turn) return null;
  const k = rise(t, turn.at, 0.25) * (1 - rise(t, turn.away, 0.35));
  const left = Math.max(0, FREEZE_LEN - 0.3 - (t - turn.at));
  const count = Math.ceil(left / ((FREEZE_LEN - 0.3) / 3));
  const ring = Math.max(0, Math.min(1, left / (FREEZE_LEN - 0.3)));
  const revealed = t >= turn.reveal;
  const RR = 40;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: k }}>
      {/* Below the search box: what is being asked about stays readable. */}
      <div style={{ position: "absolute", left: 0, top: 822, width: 1080, height: 470, background: "rgba(7,7,11,0.96)" }} />
      <div style={{ position: "absolute", left: 96, width: 834, top: 842, display: "flex", alignItems: "center", gap: 24 }}>
        <svg width={2 * RR + 12} height={2 * RR + 12}>
          <circle cx={RR + 6} cy={RR + 6} r={RR} stroke="#2C2E36" strokeWidth={10} fill="none" />
          <circle
            cx={RR + 6}
            cy={RR + 6}
            r={RR}
            stroke={revealed ? INK : ACCENT}
            strokeWidth={10}
            fill="none"
            strokeDasharray={`${2 * Math.PI * RR * (revealed ? 1 : ring)} ${2 * Math.PI * RR}`}
            transform={`rotate(-90 ${RR + 6} ${RR + 6})`}
            strokeLinecap="round"
          />
          <text x={RR + 6} y={RR + 19} textAnchor="middle" fill={INK} style={{ ...MONO, fontSize: 40, fontWeight: 800 } as CSSProperties}>
            {revealed ? "✓" : count > 0 ? count : ""}
          </text>
        </svg>
        <div>
          <div style={{ ...MONO, fontSize: 24, color: ACCENT, fontWeight: 700, letterSpacing: "0.08em" }}>YOUR TURN · ANSWER BEFORE HE DOES</div>
          <div style={{ fontSize: 46, fontWeight: 800, letterSpacing: "-0.03em", color: INK, marginTop: 4, whiteSpace: "nowrap" }}>{turn.question}</div>
        </div>
      </div>
      {turn.chips.map((c, i) => {
        const right = i === turn.right;
        const r = revealed ? rise(t, turn.reveal, 0.3) : 0;
        return (
          <div
            key={c}
            style={{
              position: "absolute",
              left: 96,
              width: 740,
              top: 960 + i * 104,
              height: 86,
              borderRadius: 43,
              border: `4px solid ${right && r > 0.5 ? INK : "#3A3D47"}`,
              background: right && r > 0.5 ? INK : PANEL,
              color: right && r > 0.5 ? "#0B0B0E" : INK,
              display: "flex",
              alignItems: "center",
              paddingLeft: 34,
              gap: 24,
              fontSize: 40,
              fontWeight: 800,
              opacity: (revealed && !right ? 1 - 0.65 * r : 1) * rise(t, turn.at + 0.15 + 0.12 * i, 0.25),
              transform: `scale(${right ? 1 + 0.05 * pulse(t, turn.reveal, 0.4) : 1})`,
            }}
          >
            <span style={{ ...MONO, fontSize: 28, color: right && r > 0.5 ? "#0B0B0E" : DIM }}>{String.fromCharCode(65 + i)}</span>
            <span style={{ whiteSpace: "pre" }}>{c}</span>
            {right && revealed ? (
              <span style={{ marginLeft: "auto", marginRight: 26, transform: `scale(${pop(t, turn.reveal, 0.4)})`, display: "flex" }}>
                <PotatoMark />
              </span>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

// Board and head ---------------------------------------------------------------------

export const Board: React.FC<{ t: number }> = ({ t }) => {
  const turn = turnUp(t);
  const dim = turn ? rise(t, turn.at, 0.25) * (1 - rise(t, turn.away, 0.35)) : 0;
  return (
    <>
      <Search t={t} />
      <Field t={t} />
      <div style={{ position: "absolute", inset: 0, filter: dim > 0.01 ? `blur(${6 * dim}px)` : undefined }}>
        <Article t={t} />
        <Vectors t={t} />
        <Angle t={t} />
        <Tokens t={t} />
        <Table t={t} />
      </div>
      <YourTurn t={t} />
    </>
  );
};

const ROUNDS = [-1, S(5) - 0.2, S(7) - 0.25];
export const Head: React.FC<{ t: number }> = ({ t }) => {
  const round = ROUNDS.filter((a) => t >= a).length;
  return (
    <>
      <div style={{ position: "absolute", top: 248, left: 96, width: 888, fontSize: 76, fontWeight: 800, letterSpacing: "-0.05em", lineHeight: 1, color: INK, whiteSpace: "nowrap" }}>
        Fix our search
      </div>
      <div style={{ position: "absolute", top: 352, left: 96, display: "flex", gap: 12, alignItems: "center", ...MONO, fontSize: 26, color: DIM }}>
        <span>AI round</span>
        <span style={{ marginLeft: 14 }}>question</span>
        {[1, 2, 3].map((i) => (
          <span
            key={i}
            style={{
              width: 16,
              height: 16,
              borderRadius: 8,
              background: i <= round ? INK : "#3A3B42",
              transform: `scale(${i === round && i > 1 ? 1 + 0.4 * (1 - rise(t, ROUNDS[i - 1], 0.4)) : 1})`,
            }}
          />
        ))}
      </div>
    </>
  );
};

