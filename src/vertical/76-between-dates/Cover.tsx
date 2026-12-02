import { AbsoluteFill } from "remotion";
import { Lockup } from "../../shared/brand/Lockup";
import { theme } from "../../shared/brand/theme";
import { SQUARE_TOP, WIDTH } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";
import { Calendar, Query } from "./Scene";

/**
 * The query, the month's bars with the range ending at the start of the 30th,
 * and the headline: Cyber Monday made $0. Everything sits inside the square
 * crop, 420 to 1500.
 */
export const BetweenDatesCover: React.FC = () => (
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
    <Headline top={SQUARE_TOP + 72} size={76}>
      Our November report:
    </Headline>
    <Headline top={SQUARE_TOP + 150} size={76} color={ACCENT}>
      Cyber Monday made $0.
    </Headline>
    {/* The query and the calendar move down together, so the links from the dates to the posts still meet. */}
    <div style={{ position: "absolute", inset: 0, transform: "translateY(300px)" }}>
      <Query t={6} />
      <Calendar t={6} />
    </div>
  </AbsoluteFill>
);
