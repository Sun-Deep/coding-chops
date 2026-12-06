import { AbsoluteFill } from "remotion";
import { Lockup } from "../../shared/brand/Lockup";
import { theme } from "../../shared/brand/theme";
import { SQUARE_TOP, WIDTH } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";
import { B, Board } from "./Scene";

/** The search box with "0 results" and the article it missed. Inside the square crop, 420 to 1500. */
export const SemanticSearchCover: React.FC = () => (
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
      AI interview question.
    </Headline>
    <Headline top={SQUARE_TOP + 148} size={72} color={ACCENT}>
      Why 0 results?
    </Headline>
    <div style={{ position: "absolute", inset: 0, transform: "translateY(290px) scale(0.84)", transformOrigin: "50% 40%" }}>
      <Board t={B.duplicate1 + 1.2} />
    </div>
  </AbsoluteFill>
);
