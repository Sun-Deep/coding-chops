import { AbsoluteFill } from "remotion";
import { Lockup } from "../../shared/brand/Lockup";
import { theme } from "../../shared/brand/theme";
import { SQUARE_TOP, WIDTH } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";
import { Board } from "./Scene";

/** Round 1's snippet and the two queues, before anything prints. Inside the square crop, 420 to 1500. */
export const EventLoopCover: React.FC = () => (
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
      What does this print?
    </Headline>
    <Headline top={SQUARE_TOP + 148} size={72} color={ACCENT}>
      Most say B before C.
    </Headline>
    <div style={{ position: "absolute", inset: 0, transform: "translateY(290px) scale(0.86)", transformOrigin: "50% 40%" }}>
      <Board t={3} />
    </div>
  </AbsoluteFill>
);
