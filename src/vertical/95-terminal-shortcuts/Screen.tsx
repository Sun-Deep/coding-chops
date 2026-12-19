import { useCurrentFrame } from "remotion";
import { theme } from "../../shared/brand/theme";
import timeline from "./timeline.json";

export const SCREEN_W = 1180;
export const SCREEN_H = 1250;

/** The ten, in the order the keys are pressed, in three groups. */
export const SHORTCUTS: Array<{ key: string; does: string; gap?: boolean }> = [
  { key: "A", does: "Jump to start" },
  { key: "E", does: "Jump to end" },
  { key: "W", does: "Delete a word" },
  { key: "U", does: "Clear the line" },
  { key: "Y", does: "Paste it back" },
  { key: "R", does: "Search history", gap: true },
  { key: "L", does: "Clear the screen" },
  { key: "C", does: "Stop the program", gap: true },
  { key: "Z", does: "Pause the program" },
  { key: "D", does: "Log out" },
];

// The brand orange, set deeper: Blender's film response pales a lit screen.
const ACCENT = "#FF5A0E";
const ROW = 96;
const GAP = 26;
const MONO = {
  fontFamily: theme.monoFamily,
  fontVariantLigatures: "none",
} as const;

/**
 * What the monitor shows: the command line, then all ten shortcuts, every one
 * readable from the first frame to the last. Orange marks only the row whose
 * keys are down, and the cursor. Blender maps this onto the monitor.
 */
export const ShortcutScreen: React.FC<{
  line: string;
  cursor: number;
  active: string | null;
  /** True when the line is what a program printed, so it has no prompt. */
  output?: boolean;
}> = ({ line, cursor, active, output }) => {
  let top = 196;
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        background: "#0E1219",
        color: "#F3EEE4",
        fontFamily: theme.fontFamily,
      }}
    >
      <div
        style={{
          position: "absolute",
          left: 44,
          right: 44,
          top: 40,
          height: 120,
          borderRadius: 20,
          background: "#1A202C",
          display: "flex",
          alignItems: "center",
          paddingLeft: 40,
          fontSize: 62,
          fontWeight: 500,
          whiteSpace: "pre",
          ...MONO,
        }}
      >
        {output ? null : <span style={{ color: "#8C93A3" }}>{"$ "}</span>}
        <span
          style={{
            position: "relative",
            color: output ? "#B9BFCB" : undefined,
          }}
        >
          {line || " "}
          <span
            style={{
              position: "absolute",
              left: `${cursor}ch`,
              top: -2,
              width: "1ch",
              height: 82,
              background: ACCENT,
              opacity: cursor < 0 ? 0 : 0.85,
            }}
          />
        </span>
      </div>
      {SHORTCUTS.map(({ key, does, gap }) => {
        top += gap ? GAP : 0;
        const y = top;
        top += ROW;
        const on = active === key;
        return (
          <div key={key}>
            {gap ? (
              <div
                style={{
                  position: "absolute",
                  left: 84,
                  right: 84,
                  top: y - GAP / 2 - 1,
                  height: 2,
                  background: "#2A3140",
                }}
              />
            ) : null}
            <div
              style={{
                position: "absolute",
                left: 44,
                right: 44,
                top: y + 4,
                height: ROW - 8,
                borderRadius: 18,
                background: on ? ACCENT : "transparent",
                color: on ? "#1B0F08" : "#F3EEE4",
                display: "flex",
                alignItems: "center",
                paddingLeft: 40,
                fontSize: 64,
                fontWeight: on ? 700 : 600,
                letterSpacing: "-0.015em",
              }}
            >
              <span style={{ width: 300, color: on ? "#1B0F08" : "#D9B48A" }}>
                Ctrl {key}
              </span>
              {does}
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** Every state the monitor goes through, one a frame, for Blender to map on. */
export const SCREEN_STATES = timeline.states.length;
export const ScreenStates: React.FC = () => (
  <ShortcutScreen {...timeline.states[useCurrentFrame()]} />
);
