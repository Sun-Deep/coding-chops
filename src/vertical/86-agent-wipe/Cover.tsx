import { AbsoluteFill, Img, staticFile } from "remotion";
import run from "../../../curriculum/vertical/86-agent-wipe/runs/wipe-01.json";
import { Lockup } from "../../shared/brand/Lockup";
import { theme } from "../../shared/brand/theme";
import {
  SQUARE_BOTTOM,
  SQUARE_TOP,
  WIDTH,
} from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";

const PICTURE_TOP = SQUARE_TOP + 262;

/**
 * The result, then the scene: the emptied recipe box, the full bin, the robot
 * pleased with itself. Everything inside the square crop, 420 to 1500, the
 * title on solid ground and the picture below it at a hard edge.
 */
export const AgentWipeCover: React.FC = () => (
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
        src={staticFile("vr86/cover-frame.png")}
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
    <Headline top={SQUARE_TOP + 72} size={74}>
      The AI agent wiped
    </Headline>
    <Headline top={SQUARE_TOP + 150} size={74}>
      production in{" "}
      <span style={{ color: ACCENT }}>{Math.round(run.wipe.ms)} ms.</span>
    </Headline>
  </AbsoluteFill>
);
