import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

// P-004: swap content at the moment of maximum occlusion (motion-blur peak).
// One continuous vertical scroll; the card's content changes at peak velocity.
const MOVE_START = 10, MOVE_END = 32; // 22 frames @60fps ≈ 370 ms, matches L11 measurement
const ease = Easing.bezier(0.16, 1, 0.3, 1); // expo-out
const travel = 900;

const posAt = (f: number) => interpolate(f, [MOVE_START, MOVE_END], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });

export const BlurSwap: React.FC = () => {
  const f = useCurrentFrame();
  const p = posAt(f);
  const velocity = Math.abs(posAt(f + 0.5) - posAt(f - 0.5)) * travel; // px per frame
  // continuous scroll: card A leaves upward, card B arrives from below, as one strip
  const y = -p * travel;
  const blur = Math.min(velocity * 0.6, 60);
  // swap = the frame of peak velocity (first frame of the move for expo-out)
  const showB = p > 0.5;
  return (
    <AbsoluteFill style={{ background: "#f4f4f2" }}>
      <svg width="0" height="0"><filter id="vblur"><feGaussianBlur stdDeviation={`0 ${blur}`} /></filter></svg>
      <AbsoluteFill style={{ filter: "url(#vblur)", transform: `translateY(${y + (showB ? travel : 0)}px)` }}>
        <div style={{ position: "absolute", left: 240, top: 290, width: 600, height: 500, borderRadius: 36, background: "white", boxShadow: "0 30px 80px rgba(0,0,0,.08)", padding: 56, fontFamily: "Helvetica Neue, Arial" }}>
          {showB ? (
            <>
              <div style={{ fontSize: 34, color: "#888" }}>Settings</div>
              {["Daily goal", "Reminders", "Focus mode"].map((s, i) => (
                <div key={s} style={{ marginTop: i ? 26 : 50, height: 70, borderRadius: 18, background: "#f1f1ef", display: "flex", alignItems: "center", paddingLeft: 28, fontSize: 32 }}>{s}</div>
              ))}
            </>
          ) : (
            <>
              <div style={{ fontSize: 34, color: "#888" }}>Today</div>
              <div style={{ fontSize: 170, fontWeight: 700, marginTop: 40, fontVariantNumeric: "tabular-nums" }}>2:45</div>
            </>
          )}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
