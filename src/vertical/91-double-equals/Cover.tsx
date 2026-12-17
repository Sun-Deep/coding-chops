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
 * The claim, then the comparison that caused it, then Moose and Bean at the
 * bench with the keyboard box. Everything inside the square crop, 420 to
 * 1500, the title on solid ground and the picture below it at a hard edge.
 */
export const DoubleEqualsCover: React.FC = () => (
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
        src={staticFile("vr91/cover-frame.jpg")}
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
      <span style={{ color: ACCENT }}>Two equals signs</span>
    </Headline>
    <Headline top={SQUARE_TOP + 152} size={78}>
      gave away a keyboard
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
      <span style={{ color: "#C3E88D" }}>"" </span>
      <span style={{ color: ACCENT }}>==</span>
      <span style={{ color: "#F78C6C" }}> 0</span>
      <span style={{ color: "#7E879A", fontSize: 52 }}> → </span>
      <span style={{ color: ACCENT }}>true</span>
    </div>
  </AbsoluteFill>
);
