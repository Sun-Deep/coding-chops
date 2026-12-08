import { AbsoluteFill, Img, staticFile } from "remotion";
import run from "../../../curriculum/vertical/85-join-or/runs/join-01.json";
import { Lockup } from "../../shared/brand/Lockup";
import { theme } from "../../shared/brand/theme";
import {
  SQUARE_BOTTOM,
  SQUARE_TOP,
  WIDTH,
} from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";

const slow = run.slow.explain_execution_ms / 1000;
const SLOW = `${Math.floor(slow / 60)} min ${Math.round(slow % 60)} s`;
const FAST = `${run.fast.median_ms.toFixed(1)} ms`;
const PICTURE_TOP = SQUARE_TOP + 262;

/**
 * The result, then the two of them. Everything inside the square crop, 420 to
 * 1500. The title sits on solid ground and the picture starts below it at a
 * hard edge, the rule from VR64's cover review. The picture is film frame 90:
 * Egg's arm up at the stuck report, Potato unmoved.
 */
export const JoinOrCover: React.FC = () => (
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
        src={staticFile("vr85/cover-frame.png")}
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
      One OR in a JOIN.
    </Headline>
    <Headline top={SQUARE_TOP + 150} size={74} color={ACCENT}>
      {SLOW} → {FAST}
    </Headline>
  </AbsoluteFill>
);
