import type { CSSProperties, ReactNode } from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { theme } from "../../shared/brand/theme";
import { EggFace, PotatoFace } from "../../shared/vertical/EggPotatoCaptions";
import { ACCENT } from "../../shared/vertical/palette";
import { Watermark } from "../../shared/vertical/Watermark";
import { SplitMock } from "./Split";

/**
 * Layout options for VR85, drawn over the Blender look stills so the creator
 * can pick one before the film is built. Not a shot list and not approved copy:
 * the lines are from the beats draft and the numbers from a throwaway run.
 *
 * film   the render fills the frame, short punchy captions in the lower middle,
 *        numbers arrive as bubbles in the scene, code lives on their tablet.
 * split  the query is pinned in an editor panel on top for the whole cut, the
 *        two of them act in the stage below it, captions with their faces.
 * show   film, plus reality-show grammar: confessional cut-aways with a name
 *        card, and the time stamped on screen as the deadline closes in.
 */
export type MockProps = { layout: "film" | "split" | "show"; shot: number };

const look = (name: string) => staticFile(`vr85/look/${name}.png`);
const MONO: CSSProperties = {
  fontFamily: theme.monoFamily,
  fontVariantLigatures: "none",
  fontFeatureSettings: '"liga" 0, "calt" 0',
};
const SANS: CSSProperties = { fontFamily: theme.fontFamily };
const SYNTAX = { plain: "#D6D6DE", kw: "#C792EA", dim: "#6B7080" };

const Plate: React.FC<{ name: string; top?: number; height?: number }> = ({
  name,
  top = 0,
  height = 1920,
}) => (
  <Img
    src={look(name)}
    style={{ position: "absolute", left: 0, top, width: 1080, height }}
  />
);

/** A dark wash at the top so the mark and a headline sit on something quiet. */
const TopWash: React.FC<{ to?: number }> = ({ to = 520 }) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      top: 0,
      width: 1080,
      height: to,
      background:
        "linear-gradient(#000000D9 0%, #00000099 55%, #00000000 100%)",
    }}
  />
);

/** Big two-to-four word captions, outlined, in the lower middle of the picture. */
const Punchy: React.FC<{
  children: ReactNode;
  top?: number;
  who: "egg" | "potato";
}> = ({ children, top = 1215, who }) => (
  <div
    style={{
      position: "absolute",
      top,
      left: 96,
      width: 834,
      textAlign: "center",
    }}
  >
    <div
      style={{
        display: "inline-block",
        ...SANS,
        fontSize: 28,
        fontWeight: 900,
        letterSpacing: "0.08em",
        padding: "4px 16px",
        borderRadius: 10,
        marginBottom: 12,
        background: who === "egg" ? "#F4EEE3" : "#B88A55",
        color: "#141418",
      }}
    >
      {who === "egg" ? "EGG" : "POTATO"}
    </div>
    <div
      style={{
        ...SANS,
        fontSize: 70,
        fontWeight: 800,
        letterSpacing: "-0.03em",
        lineHeight: 1.05,
        color: "#FFFFFF",
        WebkitTextStroke: "10px #000000",
        paintOrder: "stroke fill",
        textShadow: "0 6px 18px #000000AA",
      }}
    >
      {children}
    </div>
  </div>
);

/** A number arriving in the scene, the way a curiosity reel pops an icon over the picture. */
const Bubble: React.FC<{
  x: number;
  y: number;
  children: ReactNode;
  tail?: "left" | "right";
}> = ({ x, y, children, tail = "left" }) => (
  <div style={{ position: "absolute", left: x, top: y }}>
    <div
      style={{
        background: "#FBF8F1",
        borderRadius: 34,
        padding: "18px 30px",
        boxShadow: "0 14px 40px #000000AA",
        ...MONO,
        fontSize: 64,
        fontWeight: 800,
        color: "#141418",
      }}
    >
      {children}
    </div>
    <div
      style={{
        position: "absolute",
        bottom: -22,
        [tail]: 46,
        width: 0,
        height: 0,
        borderLeft: "18px solid transparent",
        borderRight: "18px solid transparent",
        borderTop: "26px solid #FBF8F1",
      }}
    />
  </div>
);

const Headline: React.FC<{ children: ReactNode; top?: number }> = ({
  children,
  top = 250,
}) => (
  <div
    style={{
      position: "absolute",
      top,
      left: 96,
      width: 888,
      textAlign: "center",
      ...SANS,
      fontSize: 88,
      fontWeight: 800,
      letterSpacing: "-0.05em",
      lineHeight: 1.0,
      color: "#F2F2F4",
    }}
  >
    {children}
  </div>
);

// Split ------------------------------------------------------------------------------

type Tok = [string, keyof typeof SYNTAX | "accent"];
const Editor: React.FC<{
  rows: Tok[][];
  status: ReactNode;
  hot?: number[];
}> = ({ rows, status, hot = [] }) => (
  <div
    style={{
      position: "absolute",
      left: 60,
      top: 250,
      width: 960,
      height: 470,
      borderRadius: 26,
      background: "#0E1119",
      border: "2px solid #1E2433",
      overflow: "hidden",
    }}
  >
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 12,
        padding: "18px 26px",
        borderBottom: "2px solid #1A2030",
        ...MONO,
        fontSize: 26,
        color: SYNTAX.dim,
      }}
    >
      {["#3A3F4C", "#3A3F4C", "#3A3F4C"].map((c, i) => (
        <span
          key={i}
          style={{ width: 14, height: 14, borderRadius: 7, background: c }}
        />
      ))}
      <span style={{ marginLeft: 10 }}>sales_report.sql</span>
      <span style={{ marginLeft: "auto" }}>{status}</span>
    </div>
    <div style={{ padding: "14px 0", ...MONO, fontSize: 40, lineHeight: 1.42 }}>
      {rows.map((row, i) => (
        <div
          key={i}
          style={{
            padding: "0 30px",
            whiteSpace: "pre",
            background: hot.includes(i) ? "#FF7A3324" : undefined,
            borderLeft: hot.includes(i)
              ? `6px solid ${ACCENT}`
              : "6px solid transparent",
          }}
        >
          {row.map(([t, k], j) => (
            <span
              key={j}
              style={{
                color: k === "accent" ? ACCENT : SYNTAX[k],
                fontWeight: k === "accent" ? 800 : 400,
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
    ["... JOIN", "kw"],
    [" customers c", "plain"],
  ],
  [
    ["  ON", "kw"],
    [" o.customer_id = c.id", "plain"],
  ],
  [["UNION ALL", "accent"]],
  [
    ["... JOIN", "kw"],
    [" customers c", "plain"],
  ],
  [
    ["  ON", "kw"],
    [" o.email = c.email", "plain"],
  ],
];

const FaceCaption: React.FC<{ who: "egg" | "potato"; children: ReactNode }> = ({
  who,
  children,
}) => (
  <>
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 1240,
        width: 1080,
        height: 680,
        background:
          "linear-gradient(#00000000 0%, #000000CC 30%, #000000E6 100%)",
      }}
    />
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
          <EggFace open={0.4} blink={0} />
        ) : (
          <PotatoFace open={0.3} blink={0} />
        )}
      </div>
      <div
        style={{
          paddingBottom: 6,
          ...SANS,
          fontSize: 40,
          fontWeight: 700,
          letterSpacing: "-0.012em",
          lineHeight: 1.25,
          color: "#F2F2F4",
          textShadow: "0 2px 10px #000",
        }}
      >
        {children}
      </div>
    </div>
  </>
);

const Status: React.FC<{ children: ReactNode; hot?: boolean }> = ({
  children,
  hot,
}) => (
  <span
    style={{ color: hot ? ACCENT : SYNTAX.dim, fontWeight: hot ? 800 : 400 }}
  >
    {children}
  </span>
);

const Stage: React.FC<{
  name: string;
  top?: number;
  height?: number;
  offset?: number;
}> = ({ name, top = 700, height = 1220, offset = 0 }) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      top,
      width: 1080,
      height,
      overflow: "hidden",
    }}
  >
    <Img
      src={look(name)}
      style={{ position: "absolute", left: 0, top: offset, width: 1080 }}
    />
  </div>
);

// Show -------------------------------------------------------------------------------

const NameCard: React.FC<{ name: string; role: string; top?: number }> = ({
  name,
  role,
  top = 1090,
}) => (
  <div
    style={{
      position: "absolute",
      left: 96,
      top,
      display: "flex",
      flexDirection: "column",
      alignItems: "flex-start",
    }}
  >
    <div
      style={{
        background: "#FFFFFF",
        color: "#111114",
        ...SANS,
        fontSize: 46,
        fontWeight: 900,
        letterSpacing: "-0.02em",
        padding: "8px 22px 6px",
      }}
    >
      {name}
    </div>
    <div
      style={{
        background: "#111114E6",
        color: "#E9E9EE",
        ...MONO,
        fontSize: 26,
        padding: "10px 22px",
      }}
    >
      {role}
    </div>
  </div>
);

const Clock: React.FC<{ time: string; hot?: boolean }> = ({ time, hot }) => (
  <div
    style={{
      position: "absolute",
      right: 96,
      top: 182,
      display: "flex",
      alignItems: "center",
      gap: 14,
      background: "#000000B3",
      borderRadius: 14,
      padding: "10px 20px",
      ...MONO,
      fontSize: 40,
      fontWeight: 800,
      color: hot ? ACCENT : "#F2F2F4",
    }}
  >
    <span
      style={{
        width: 16,
        height: 16,
        borderRadius: 8,
        background: hot ? ACCENT : "#F2F2F4",
      }}
    />
    {time}
  </div>
);

export const LayoutMock: React.FC<MockProps> = ({ layout, shot }) => {
  let body: ReactNode = null;
  if (layout === "film") {
    if (shot === 1)
      body = (
        <>
          <Plate name="open" />
          <TopWash to={560} />
          <Headline>
            One JOIN.
            <br />
            Forty minutes.
          </Headline>
        </>
      );
    if (shot === 2)
      body = (
        <>
          <Plate name="egg_panic" />
          <TopWash />
          <Bubble x={600} y={300} tail="left">
            40:12
          </Bubble>
          <Punchy who="egg" top={1250}>
            It's still running!
          </Punchy>
        </>
      );
    if (shot === 3)
      body = (
        <>
          <Plate name="mechanism" />
          <TopWash />
          <Bubble x={560} y={250} tail="left">
            × 20,000
          </Bubble>
          <Punchy who="potato" top={1300}>
            A billion flips.
          </Punchy>
        </>
      );
    if (shot === 4)
      body = (
        <>
          <Plate name="reaction" />
          <TopWash />
          <Bubble x={380} y={300}>
            <span style={{ color: ACCENT }}>7 ms</span>
          </Bubble>
          <Punchy who="egg" top={1250}>
            Seven milliseconds?!
          </Punchy>
        </>
      );
  }
  if (layout === "split") return <SplitMock shot={shot} />;
  if (layout === ("old-split" as string)) {
    const stage = (name: string, offset = 0) => (
      <Stage name={name} offset={offset} />
    );
    if (shot === 1)
      body = (
        <>
          {stage("stage", 0)}
          <Editor rows={QUERY} status={<Status>running 40:12</Status>} />
          <FaceCaption who="potato">
            It's one JOIN, Egg. Two tables.
          </FaceCaption>
        </>
      );
    if (shot === 2)
      body = (
        <>
          {stage("mechanism", -380)}
          <Editor
            rows={QUERY}
            hot={[4]}
            status={<Status hot>1,000,000,000 pairs</Status>}
          />
          <FaceCaption who="potato">
            With the OR it can't look anything up. So it checks every card.
          </FaceCaption>
        </>
      );
    if (shot === 3)
      body = (
        <>
          {stage("reaction", -360)}
          <Editor
            rows={FIXED}
            hot={[2]}
            status={<Status hot>done in 7 ms</Status>}
          />
          <FaceCaption who="egg">Seven milliseconds?!</FaceCaption>
        </>
      );
  }
  if (layout === "show") {
    if (shot === 1)
      body = (
        <>
          <Plate name="egg_confessional" />
          <TopWash />
          <NameCard name="EGG" role="wrote the query" />
          <Punchy who="egg" top={1255}>
            I only added the OR
            <br />
            for the guests.
          </Punchy>
        </>
      );
    if (shot === 2)
      body = (
        <>
          <Plate name="potato_deadpan" />
          <TopWash />
          <NameCard name="POTATO" role="has seen this before" />
          <Punchy who="potato" top={1290}>
            She added one word.
          </Punchy>
        </>
      );
    if (shot === 3)
      body = (
        <>
          <Plate name="egg_panic" />
          <TopWash />
          <Clock time="8:59 PM" hot />
          <Punchy who="egg" top={1250}>
            Potato, it's 8:59!
          </Punchy>
        </>
      );
  }
  return (
    <AbsoluteFill style={{ background: "#0B0B0D" }}>
      {body}
      <Watermark />
    </AbsoluteFill>
  );
};
