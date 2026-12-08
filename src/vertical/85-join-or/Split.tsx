import type { CSSProperties, ReactNode } from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { theme } from "../../shared/brand/theme";
import { LEFT, RIGHT } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Watermark } from "../../shared/vertical/Watermark";

/**
 * The split layout for code reels, as a still mock for review. One grid:
 *
 *   y 190         the mark, at the 96 px margin
 *   y 262         the code card, 96 to 984, height set by its lines
 *   card + 0..170 the scene fades up out of the dark ground, no hard edge
 *   ~y 1000-1300  their faces
 *   y 1460        the subtitle baseline, centred, plain
 *   y 1500 down   platform caption and controls; dark ground
 *
 * The card's left edge, the code's first column and the mark share x 96 / 96+gutter,
 * so nothing floats off the grid.
 */

const GROUND = "#0B0B0D";
const MONO: CSSProperties = {
  fontFamily: theme.monoFamily,
  fontVariantLigatures: "none",
  fontFeatureSettings: '"liga" 0, "calt" 0',
};
const SANS: CSSProperties = { fontFamily: theme.fontFamily };
const C = { plain: "#D6D6DE", kw: "#C792EA", dim: "#6B7080", num: "#454B5A" };

const CARD_TOP = 262;
const HEAD = 68;
const LINE = 58;
const PAD = 24;
const CODE = 38;
const GUTTER = 64;

type Tok = [string, "plain" | "kw" | "accent"];
export const cardBottom = (lines: number) =>
  CARD_TOP + HEAD + PAD * 2 + LINE * lines;

const Pill: React.FC<{ hot?: boolean; children: ReactNode }> = ({
  hot,
  children,
}) => (
  <div
    style={{
      display: "flex",
      alignItems: "center",
      gap: 10,
      borderRadius: 999,
      padding: "7px 16px",
      ...MONO,
      fontSize: 24,
      fontWeight: hot ? 700 : 500,
      color: hot ? ACCENT : "#A8AEBD",
      background: hot ? "#FF7A331F" : "#1A1F2B",
    }}
  >
    <span
      style={{
        width: 10,
        height: 10,
        borderRadius: 5,
        background: hot ? ACCENT : "#A8AEBD",
      }}
    />
    {children}
  </div>
);

const Card: React.FC<{
  file: string;
  status: ReactNode;
  rows: Tok[][];
  hot?: number[];
}> = ({ file, status, rows, hot = [] }) => (
  <div
    style={{
      position: "absolute",
      left: LEFT,
      top: CARD_TOP,
      width: RIGHT - LEFT,
      height: cardBottom(rows.length) - CARD_TOP,
      borderRadius: 22,
      background: "#0F131B",
      border: "1px solid #232A38",
      boxShadow: "0 24px 60px #000000B0",
      overflow: "hidden",
    }}
  >
    <div
      style={{
        height: HEAD,
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        padding: "0 22px 0 24px",
        borderBottom: "1px solid #1C2230",
      }}
    >
      <span style={{ ...MONO, fontSize: 26, color: "#8A90A0" }}>{file}</span>
      {status}
    </div>
    <div style={{ paddingTop: PAD }}>
      {rows.map((row, i) => (
        <div
          key={i}
          style={{
            position: "relative",
            height: LINE,
            display: "flex",
            alignItems: "center",
            ...MONO,
            fontSize: CODE,
            whiteSpace: "pre",
            background: hot.includes(i) ? "#FF7A3317" : undefined,
          }}
        >
          {hot.includes(i) && (
            <span
              style={{
                position: "absolute",
                left: 0,
                top: 0,
                bottom: 0,
                width: 5,
                background: ACCENT,
              }}
            />
          )}
          <span
            style={{
              width: GUTTER,
              textAlign: "right",
              color: C.num,
              fontSize: 26,
            }}
          >
            {i + 1}
          </span>
          <span style={{ width: 26 }} />
          {row.map(([t, k], j) => (
            <span
              key={j}
              style={{
                color: k === "accent" ? ACCENT : C[k],
                fontWeight: k === "accent" ? 700 : 400,
              }}
            >
              {t}
            </span>
          ))}
        </div>
      ))}
    </div>
  </div>
);

/** The scene below the card. Fades up out of the ground, fades back down under the platform caption. */
const Scene: React.FC<{ plate: string; offset: number; under: number }> = ({
  plate,
  offset,
  under,
}) => (
  <>
    <Img
      src={staticFile(`vr85/look/${plate}.png`)}
      style={{ position: "absolute", left: 0, top: offset, width: 1080 }}
    />
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: 1080,
        height: under + 300,
        background: `linear-gradient(${GROUND} 0px, ${GROUND} ${under + 20}px, ${GROUND}B3 ${under + 110}px, ${GROUND}00 ${under + 300}px)`,
      }}
    />
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 1240,
        width: 1080,
        height: 680,
        background: `linear-gradient(${GROUND}00 0px, ${GROUND}C7 220px, ${GROUND} 420px)`,
      }}
    />
  </>
);

const Subtitle: React.FC<{ children: ReactNode }> = ({ children }) => (
  <div
    style={{
      position: "absolute",
      left: 150,
      width: 780,
      bottom: 1920 - 1460,
      textAlign: "center",
      ...SANS,
      fontSize: 46,
      fontWeight: 700,
      letterSpacing: "-0.015em",
      lineHeight: 1.24,
      color: "#F4F4F6",
      textShadow: "0 2px 12px #000000",
    }}
  >
    {children}
  </div>
);

const QUERY: Tok[][] = [
  [
    ["SELECT", "kw"],
    [" c.name, o.total", "plain"],
  ],
  [
    ["FROM", "kw"],
    [" orders o", "plain"],
  ],
  [
    ["JOIN", "kw"],
    [" customers c", "plain"],
  ],
  [
    ["  ON", "kw"],
    [" o.customer_id = c.id", "plain"],
  ],
  [
    ["  OR", "accent"],
    [" o.email = c.email;", "plain"],
  ],
];
const FIXED: Tok[][] = [
  [
    ["SELECT", "kw"],
    [" c.name, o.total", "plain"],
  ],
  [
    ["FROM", "kw"],
    [" orders o ", "plain"],
    ["JOIN", "kw"],
    [" customers c", "plain"],
  ],
  [
    ["  ON", "kw"],
    [" o.customer_id = c.id", "plain"],
  ],
  [["UNION ALL", "accent"]],
  [
    ["SELECT", "kw"],
    [" c.name, o.total", "plain"],
  ],
  [
    ["FROM", "kw"],
    [" orders o ", "plain"],
    ["JOIN", "kw"],
    [" customers c", "plain"],
  ],
  [
    ["  ON", "kw"],
    [" o.email = c.email", "plain"],
  ],
  [
    ["WHERE", "kw"],
    [" o.customer_id ", "plain"],
    ["IS NULL", "kw"],
    [";", "plain"],
  ],
];

export const SplitMock: React.FC<{ shot: number }> = ({ shot }) => {
  const s = [
    {
      plate: "stage",
      offset: 560,
      rows: QUERY,
      hot: [],
      status: <Pill>running 40:12</Pill>,
      line: "It's one JOIN, Egg. Two tables.",
    },
    {
      plate: "mechanism_split",
      offset: 150,
      rows: QUERY,
      hot: [4],
      status: <Pill hot>1,000,000,000 pairs</Pill>,
      line: (
        <>
          With that OR, it checks
          <br />
          every card for every ticket.
        </>
      ),
    },
    {
      plate: "reaction",
      offset: 330,
      rows: FIXED,
      hot: [3],
      status: <Pill hot>done in 7 ms</Pill>,
      line: "Seven milliseconds?!",
    },
  ][shot - 1];
  return (
    <AbsoluteFill style={{ background: GROUND }}>
      <Scene
        plate={s.plate}
        offset={s.offset}
        under={cardBottom(s.rows.length)}
      />
      <Card
        file="sales_report.sql"
        status={s.status}
        rows={s.rows}
        hot={s.hot}
      />
      <Subtitle>{s.line}</Subtitle>
      <Watermark />
    </AbsoluteFill>
  );
};
