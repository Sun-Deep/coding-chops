import { AbsoluteFill, Img, staticFile } from "remotion";
import { theme } from "../../shared/brand/theme";

/** One short line, in the strip of desk mat just below the keyboard. */
export const DeskSubtitle: React.FC<{ text: string; opacity?: number }> = ({
  text,
  opacity = 1,
}) => (
  <div
    style={{
      position: "absolute",
      left: 110,
      width: 820,
      top: 1448,
      height: 60,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      whiteSpace: "nowrap",
      opacity,
      fontFamily: theme.fontFamily,
      fontSize: 50,
      fontWeight: 700,
      letterSpacing: "-0.015em",
      color: "#FFFFFF",
      textShadow: "0 2px 10px #000000, 0 0 3px #000000",
    }}
  >
    {text}
  </div>
);

/** A frame of the reel with its subtitle, for the creator to look at. */
export const SubtitleLook: React.FC<{ text: string }> = ({ text }) => (
  <AbsoluteFill>
    <Img src={staticFile("vr95/look.png")} />
    <DeskSubtitle text={text} />
  </AbsoluteFill>
);
