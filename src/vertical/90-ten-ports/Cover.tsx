import { AbsoluteFill, Img, staticFile } from "remotion";
import { Lockup } from "../../shared/brand/Lockup";
import { theme } from "../../shared/brand/theme";
import { SQUARE_TOP, WIDTH } from "../../shared/vertical/geometry";
import { ACCENT } from "../../shared/vertical/palette";
import { Headline } from "../../shared/vertical/type";
import { PORTS, Sign } from "./Reel";

const LAST = 389;
const SCALE = 0.8;
const DROP = 290;

/**
 * The title, then the whole building with all ten signs, from the reel's last
 * frame, scaled so title and building both sit inside the square crop
 * (420 to 1500).
 */
export const TenPortsCover: React.FC = () => (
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
        top: 0,
        width: WIDTH,
        height: 1920,
        transformOrigin: "50% 0",
        transform: `translateY(${DROP}px) scale(${SCALE})`,
      }}
    >
      <Img
        src={staticFile("vr90/cover-frame.jpg")}
        style={{ position: "absolute", left: 0, top: 0, width: WIDTH }}
      />
      {PORTS.map((p, i) => (
        <Sign key={p} i={i} frame={LAST} t={99} />
      ))}
    </div>
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: WIDTH,
        height: SQUARE_TOP + 225,
        background: `linear-gradient(${theme.colors.black} 0px, ${theme.colors.black} ${SQUARE_TOP + 190}px, transparent ${SQUARE_TOP + 225}px)`,
      }}
    />
    {/* The scaled picture is narrower than the frame; fade its edges out. */}
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: WIDTH,
        height: 1920,
        background: `linear-gradient(90deg, ${theme.colors.black} 108px, transparent 210px, transparent 870px, ${theme.colors.black} 972px)`,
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
    <Headline top={SQUARE_TOP + 60} size={72}>
      <span style={{ color: ACCENT }}>10 ports</span> every
    </Headline>
    <Headline top={SQUARE_TOP + 132} size={72}>
      developer should know
    </Headline>
  </AbsoluteFill>
);
