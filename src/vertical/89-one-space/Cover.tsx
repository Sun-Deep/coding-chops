import { AbsoluteFill, Img, staticFile } from "remotion";
import { Lockup } from "../../shared/brand/Lockup";
import { theme } from "../../shared/brand/theme";
import {
  SQUARE_BOTTOM,
  SQUARE_TOP,
  WIDTH,
} from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";

const PICTURE_TOP = SQUARE_TOP + 400;

/**
 * The claim, then the command with its stray space lit, then the labels
 * falling off the wall behind the two of them. Everything inside the square crop, 420 to 1500, the title on
 * solid ground and the picture below it at a hard edge.
 */
export const OneSpaceCover: React.FC = () => (
  <AbsoluteFill
    style={{
      fontFamily: theme.fontFamily,
      color: theme.colors.chalk,
      background: theme.colors.black,
    }}
  >
    <div
      style={{
        position: "absolute",
        left: 0,
        top: PICTURE_TOP,
        width: WIDTH,
        height: SQUARE_BOTTOM - PICTURE_TOP,
        overflow: "hidden",
      }}
    >
      <Img
        src={staticFile("vr89/cover-frame.png")}
        style={{
          position: "absolute",
          left: 0,
          top: -PICTURE_TOP + 110,
          width: WIDTH,
        }}
      />
    </div>
    <div
      style={{
        position: "absolute",
        top: SQUARE_TOP + 14,
        left: 0,
        width: WIDTH,
        display: "flex",
        justifyContent: "center",
      }}
    >
      <Lockup size={30} tone="black" />
    </div>
    <Headline top={SQUARE_TOP + 72} size={78}>
      <span style={{ color: ACCENT }}>One space</span>
    </Headline>
    <Headline top={SQUARE_TOP + 152} size={78}>
      deleted everything
    </Headline>
    <div
      style={{
        position: "absolute",
        top: SQUARE_TOP + 262,
        left: 120,
        width: WIDTH - 240,
        height: 118,
        borderRadius: 20,
        background: "#0F131B",
        border: "1px solid #232A38",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        whiteSpace: "pre",
        fontFamily: theme.monoFamily,
        fontVariantLigatures: "none",
        fontSize: 72,
        fontWeight: 700,
      }}
    >
      <span style={{ color: "#82AAFF" }}>rm </span>
      <span style={{ color: "#C792EA" }}>-rf </span>
      <span style={{ color: "#C3E88D" }}>*</span>
      <span
        style={{
          display: "inline-block",
          height: 76,
          borderRadius: 9,
          background: ACCENT,
        }}
      >
        {" "}
      </span>
      <span style={{ color: "#C3E88D" }}>.log</span>
    </div>
  </AbsoluteFill>
);
