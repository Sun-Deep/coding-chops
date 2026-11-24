import { AbsoluteFill, Img, staticFile } from "remotion";
import { Lockup } from "../../shared/brand/Lockup";
import { theme } from "../../shared/brand/theme";
import { SQUARE_TOP, WIDTH } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";

/**
 * Her installed packages with the one-line file lit, the terminal under it,
 * and both of them below the screen. The title has a black band to itself, as on VR64
 * to VR68. The image is `COVER=1 FRAMES=<COVER_FRAME>` from
 * `scripts/blender/poisoned-package/film.py`.
 */
const BAND_BOTTOM = 672;

export const PoisonedPackageCover: React.FC = () => (
  <AbsoluteFill
    style={{
      fontFamily: theme.fontFamily,
      color: theme.colors.chalk,
      background: theme.colors.black,
    }}
  >
    <Img
      src={staticFile("vr71/cover.png")}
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
      Microsoft's own package
    </Headline>
    <Headline top={SQUARE_TOP + 150} size={72} color={ACCENT}>
      stole my keys.
    </Headline>
  </AbsoluteFill>
);
