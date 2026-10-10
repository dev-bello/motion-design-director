import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

// P-012 + P-013: the square dot of the "i" becomes the next scene's background.
// variant easeIn  = hand-off accelerates into the cut (the principle)
// variant easeOut = the same move decelerating into the cut (the counter-test)
const INK = "#16181d", PAPER = "#f2efe8", ACCENT = "#ff5a1f";
const ZOOM_START = 18, ZOOM_END = 40; // 22 frames ≈ 730 ms

export const HandoffZoom: React.FC<{ variant: "easeIn" | "easeOut" }> = ({ variant }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [ZOOM_START, ZOOM_END], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
    easing: variant === "easeIn" ? Easing.in(Easing.cubic) : Easing.out(Easing.cubic),
  });
  const scale = Math.pow(90, t); // exponential scale so perceived speed is even before easing
  const handedOff = f >= ZOOM_END;
  // incoming scene settles (ease-out) — it does the slowing down
  const inT = interpolate(f, [ZOOM_END, ZOOM_END + 14], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });

  if (handedOff) {
    return (
      <AbsoluteFill style={{ background: ACCENT, alignItems: "center", justifyContent: "center" }}>
        <div style={{ fontFamily: "Helvetica Neue, Arial", fontWeight: 800, fontSize: 120, color: INK, opacity: inT, transform: `translateY(${(1 - inT) * 40}px)` }}>
          Next idea.
        </div>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      {/* scale around the dot centre, measured from the render (542.5, 442.5). A 27px origin error × 90 zoom = the dot leaves frame. */}
      <AbsoluteFill style={{ transformOrigin: "542.5px 442.5px", transform: `scale(${scale})` }}>
        <div style={{ position: "absolute", left: 0, right: 0, top: 440, textAlign: "center", fontFamily: "Helvetica Neue, Arial", fontWeight: 800, fontSize: 150, color: INK, letterSpacing: -4 }}>
          Th<span style={{ position: "relative" }}>ı
            <span style={{ position: "absolute", left: "50%", top: -14, width: 30, height: 30, marginLeft: -15, background: ACCENT }} />
          </span>nk
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
