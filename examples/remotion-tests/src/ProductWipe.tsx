import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

// P-009: the product's own entrance removes the claim by passing over it.
// Curve taken from the L08 tracked measurement (ease-out), 54 frames @60fps.
const RISE_START = 20, RISE_END = 74;
export const ProductWipe: React.FC = () => {
  const f = useCurrentFrame();
  const y = interpolate(f, [RISE_START, RISE_END], [1150, 120], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.bezier(0.25, 0.6, 0.4, 1) });
  // No removal at all: the phone is layered above the text and never leaves, so occlusion IS the exit.
  // Two earlier attempts (frame-count, then box-top check) both popped the text while glyphs were still visible.
  return (
    <AbsoluteFill style={{ background: "#eef0ea" }}>
      {(
        <div style={{ position: "absolute", top: 300, width: "100%", textAlign: "center", fontFamily: "Helvetica Neue, Arial", fontWeight: 800, fontSize: 140, color: "#15171a", letterSpacing: -4 }}>Pay it.</div>
      )}
      <div style={{ position: "absolute", left: 300, top: y, width: 480, height: 980, borderRadius: 70, background: "#15171a", padding: 18 }}>
        <div style={{ width: "100%", height: "100%", borderRadius: 54, background: "#fafaf8", padding: 40, fontFamily: "Helvetica Neue, Arial" }}>
          <div style={{ fontSize: 28, color: "#888" }}>Balance</div>
          <div style={{ fontSize: 96, fontWeight: 700, marginTop: 8 }}>₦48,200</div>
          <div style={{ marginTop: 40, height: 200, borderRadius: 28, background: "#2bd46b" }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
