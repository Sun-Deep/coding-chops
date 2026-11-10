import { AbsoluteFill, Img, staticFile } from "remotion";
import { Lockup } from "../../shared/brand/Lockup";
import { theme } from "../../shared/brand/theme";
import { SQUARE_TOP, WIDTH } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";

/**
 * Pip scared, Bao not, and the forced update on the screen above them, pulled
 * back so all of it and the sign fit the square crop. The title has a black
 * band to itself, as on VR64. The image is `COVER=1 FRAMES=94` from
 * `scripts/blender/force-push/film.py`, a frame from "five people".
 */
const BAND_BOTTOM = 672;

export const ForcePushCover: React.FC = () => (
  <AbsoluteFill
    style={{
      fontFamily: theme.fontFamily,
      color: theme.colors.chalk,
      background: theme.colors.black,
    }}
  >
    <Img
      src={staticFile("vr65/cover.png")}
      style={{ position: "absolute", inset: 0, width: WIDTH }}
    />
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
      I force pushed to main.
    </Headline>
    <Headline top={SQUARE_TOP + 150} size={72} color={ACCENT}>
      47 commits gone.
    </Headline>
  </AbsoluteFill>
);
