import { AbsoluteFill } from "remotion";
import { HandoffZoom } from "./HandoffZoom";

// README demo: the same hand-off, one variable changed (P-013).
const Panel: React.FC<{ variant: "easeIn" | "easeOut"; label: string; good: boolean }> = ({ variant, label, good }) => (
  <div style={{ width: 540, height: 675, display: "flex", flexDirection: "column", alignItems: "center" }}>
    <div style={{ width: 540, height: 540, overflow: "hidden", position: "relative" }}>
      <div style={{ width: 1080, height: 1080, transform: "scale(0.5)", transformOrigin: "0 0", position: "absolute" }}>
        <HandoffZoom variant={variant} />
      </div>
    </div>
    <div style={{ marginTop: 34, fontFamily: "Helvetica Neue, Arial", fontSize: 34, fontWeight: 700, color: good ? "#1f9d55" : "#c2410c" }}>
      {good ? "✓ " : "✗ "}{label}
    </div>
  </div>
);

export const Showcase: React.FC = () => (
  <AbsoluteFill style={{ background: "#16181d", flexDirection: "row", justifyContent: "center", alignItems: "center", gap: 24 }}>
    <Panel variant="easeIn" label="Speeds up into the cut" good />
    <Panel variant="easeOut" label="Slows down: stalls" good={false} />
  </AbsoluteFill>
);
