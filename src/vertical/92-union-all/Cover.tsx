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
 * The claim, then the result that proves it, then Pip and Mochi at the crate
 * with the money jar. Everything inside the square crop, 420 to 1500, the
 * title on solid ground and the picture below it at a hard edge.
 */
export const UnionAllCover: React.FC = () => (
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
        src={staticFile("vr92/cover-frame.jpg")}
        style={{
          position: "absolute",
          left: 0,
          top: -PICTURE_TOP + 40,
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
      <span style={{ color: ACCENT }}>UNION</span> threw away
    </Headline>
    <Headline top={SQUARE_TOP + 152} size={78}>
      two ice creams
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
        fontSize: 58,
        fontWeight: 700,
      }}
    >
      <span style={{ color: "#C792EA" }}>UNION</span>
      <span style={{ color: "#7E879A", fontSize: 44 }}> → </span>
      <span style={{ color: ACCENT }}>8 rows</span>
      <span style={{ color: "#7E879A", fontSize: 44 }}>, not </span>
      <span style={{ color: "#F78C6C" }}>10</span>
    </div>
  </AbsoluteFill>
);
