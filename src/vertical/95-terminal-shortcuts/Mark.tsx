import { AbsoluteFill } from "remotion";
import { Lockup } from "../../shared/brand/Lockup";

/** The channel lockup, printed on the monitor's chin in Blender. */
export const MonitorMark: React.FC = () => (
  <AbsoluteFill
    style={{
      background: "#0C0B0B",
      alignItems: "center",
      justifyContent: "center",
    }}
  >
    <Lockup size={110} tone="black" />
  </AbsoluteFill>
);
