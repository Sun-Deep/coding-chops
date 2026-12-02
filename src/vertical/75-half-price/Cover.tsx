import { AbsoluteFill, Img, staticFile } from "remotion";
import { Lockup } from "../../shared/brand/Lockup";
import { theme } from "../../shared/brand/theme";
import { SQUARE_TOP, WIDTH } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";

/**
 * UPDATE 2250 on the tablet, Egg and Potato below it and every tag on the
 * shelf orange. The title has a black band to itself, as on VR64 to VR73. The
 * image is `COVER=1 FRAMES=60` from `scripts/blender/half-price/film.py`.
 */
const BAND_BOTTOM = 672;

export const HalfPriceCover: React.FC = () => (
  <AbsoluteFill
    style={{
      fontFamily: theme.fontFamily,
      color: theme.colors.chalk,
      background: theme.colors.black,
    }}
  >
    <Img src={staticFile("vr75/cover.png")} style={{ position: "absolute", inset: 0, width: WIDTH }} />
    <div
      style={{
        position: "absolute",
        top: 0,
        left: 0,
        width: WIDTH,
        height: BAND_BOTTOM,
        background: theme.colors.black,
      }}
    />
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
    <Headline top={SQUARE_TOP + 72} size={72}>
      I put Nike on half price.
    </Headline>
    <Headline top={SQUARE_TOP + 150} size={72} color={ACCENT}>
      Every shoe went half price.
    </Headline>
  </AbsoluteFill>
);
