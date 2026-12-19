import { AbsoluteFill, Img, staticFile } from "remotion";
import { theme } from "../../shared/brand/theme";
import { HEIGHT, SQUARE_TOP, WIDTH } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";

const PICTURE_TOP = SQUARE_TOP + 132;
/** The row of the film frame that sits at the picture's top edge. */
const FROM = 500;

/**
 * The title, then the monitor's list with Pip and Mochi on the keyboard.
 * Everything to read is inside the square crop, 420 to 1500; the desk runs on
 * below it. The channel mark is on the monitor, so it is not repeated above.
 */
export const TerminalShortcutsCover: React.FC = () => (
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
        height: HEIGHT - PICTURE_TOP,
        overflow: "hidden",
      }}
    >
      <Img
        src={staticFile("vr95/cover-frame.jpg")}
        style={{ position: "absolute", left: 0, top: -FROM, width: WIDTH }}
      />
    </div>
    <Headline top={SQUARE_TOP + 16} size={92}>
      <span style={{ color: ACCENT }}>10</span> terminal shortcuts
    </Headline>
  </AbsoluteFill>
);
