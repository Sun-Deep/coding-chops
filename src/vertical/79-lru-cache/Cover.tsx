import { AbsoluteFill } from "remotion";
import { Lockup } from "../../shared/brand/Lockup";
import { theme } from "../../shared/brand/theme";
import { SQUARE_TOP, WIDTH } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";
import { Board } from "./Scene";

/**
 * The failing test from the cold open: the shelf with key 1 gone and get(1)
 * returning -1. Everything sits inside the square crop, 420 to 1500.
 */
export const LruCacheCover: React.FC = () => (
  <AbsoluteFill
    style={{
      fontFamily: theme.fontFamily,
      color: theme.colors.chalk,
      background: `radial-gradient(circle at 50% 42%, #151B27 0%, ${theme.colors.black} 68%)`,
    }}
  >
    <div style={{ position: "absolute", top: SQUARE_TOP + 14, left: 0, width: WIDTH, display: "flex", justifyContent: "center" }}>
      <Lockup size={30} tone="black" />
    </div>
    <Headline top={SQUARE_TOP + 72} size={72}>
      Build an LRU cache.
    </Headline>
    <Headline top={SQUARE_TOP + 148} size={72} color={ACCENT}>
      Why is get(1) -1?
    </Headline>
    <div style={{ position: "absolute", inset: 0, transform: "translateY(250px) scale(0.86)", transformOrigin: "50% 40%" }}>
      <Board t={1.5} />
    </div>
  </AbsoluteFill>
);
