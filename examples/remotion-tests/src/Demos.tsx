import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

// Short original demos for the README. Each one illustrates one principle from
// knowledge/principles.md. All designs are placeholders, not copies of any reference.
const INK = "#16181d", PAPER = "#f2efe8", ACCENT = "#ff5a1f", GREEN = "#1f9d55";
const FONT = "Helvetica Neue, Arial, sans-serif";
const expoOut = Easing.bezier(0.16, 1, 0.3, 1);
const ease = (f: number, a: number, b: number, e = expoOut) =>
  interpolate(f, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: e });

// P-004 + P-005 + P-029: press (anticipation) → fast flip out → swap at 90° → slower settle → built success.
export const FlipPay: React.FC = () => {
  const f = useCurrentFrame();
  const press = f < 18 ? 1 - 0.04 * ease(f, 12, 16) : 1;
  const out = ease(f, 18, 21, Easing.in(Easing.quad)); // ~100 ms
  const inn = ease(f, 21, 30);                          // ~300 ms
  const done = f >= 21;
  const rotY = done ? -70 * (1 - inn) : 90 * out;
  const rotX = done ? 8 * (1 - inn) : 0;
  const ring = ease(f, 30, 42), tick = ease(f, 38, 50), label = ease(f, 44, 54);
  return (
    <AbsoluteFill style={{ background: PAPER, alignItems: "center", justifyContent: "center", perspective: 1400 }}>
      <div style={{ width: 620, height: 400, borderRadius: 40, background: "white", boxShadow: "0 40px 90px rgba(0,0,0,.10)",
        transform: `scale(${press}) rotateY(${rotY}deg) rotateX(${rotX}deg)`, display: "flex", flexDirection: "column",
        alignItems: "center", justifyContent: "center", fontFamily: FONT }}>
        {!done ? (
          <>
            <div style={{ fontSize: 34, color: "#888" }}>Total</div>
            <div style={{ fontSize: 96, fontWeight: 700, color: INK, margin: "8px 0 34px" }}>₦12,500</div>
            <div style={{ background: INK, color: "white", fontSize: 38, fontWeight: 600, padding: "22px 90px", borderRadius: 999 }}>Pay</div>
          </>
        ) : (
          <>
            <svg width="150" height="150" viewBox="0 0 150 150">
              <circle cx="75" cy="75" r={68 * ring} fill={GREEN} />
              <path d="M44 78 L66 99 L108 55" stroke="white" strokeWidth="13" fill="none" strokeLinecap="round" strokeLinejoin="round"
                strokeDasharray="100" strokeDashoffset={100 * (1 - tick)} />
            </svg>
            <div style={{ fontSize: 56, fontWeight: 700, color: INK, marginTop: 26, opacity: label, transform: `translateY(${(1 - label) * 14}px)` }}>Paid</div>
          </>
        )}
      </div>
    </AbsoluteFill>
  );
};

// P-002 + P-015: word-by-word in reading order, emphasis by weight + colour, same size.
export const WordBuild: React.FC = () => {
  const f = useCurrentFrame();
  const words = [["Get", 0], ["paid", 0], ["the", 0], ["same", 1], ["day.", 1]] as const;
  return (
    <AbsoluteFill style={{ background: INK, alignItems: "center", justifyContent: "center" }}>
      <div style={{ fontFamily: FONT, fontSize: 86, letterSpacing: -2, display: "flex", gap: 20 }}>
        {words.map(([w, em], i) => {
          const t = ease(f, 8 + i * 3, 8 + i * 3 + 10);
          return (
            <span key={i} style={{ opacity: t, transform: `translateY(${(1 - t) * 18}px)`, display: "inline-block",
              color: em ? ACCENT : "#f2efe8", fontWeight: em ? 800 : 400 }}>{w}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// P-019: a morphing container keeps the eye anchored while the content rolls.
// Widths = measured text width + ~70 px padding (first guess had no padding and the text touched the pill edges).
const ROLL = [["money", 370], ["invoices", 460], ["receipts", 465], ["thanks", 385]] as const;
export const SlotPill: React.FC = () => {
  const f = useCurrentFrame();
  const STEP = 26, SWAP = 6;
  const idx = Math.min(Math.floor(f / STEP), ROLL.length - 1);
  const local = f - idx * STEP;
  const swapping = idx < ROLL.length - 1 && local >= STEP - SWAP;
  const t = swapping ? ease(local, STEP - SWAP, STEP, Easing.inOut(Easing.cubic)) : 0;
  const next = Math.min(idx + 1, ROLL.length - 1);
  const width = ROLL[idx][1] + (ROLL[next][1] - ROLL[idx][1]) * t;
  return (
    <AbsoluteFill style={{ background: PAPER, alignItems: "center", justifyContent: "center" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 26, fontFamily: FONT, fontSize: 92, fontWeight: 700, color: INK, letterSpacing: -2 }}>
        <span>Send</span>
        <div style={{ width, height: 132, borderRadius: 999, background: ACCENT, overflow: "hidden", position: "relative" }}>
          {[idx, next].map((k, j) => (j === 1 && !swapping) ? null : (
            <div key={j} style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", color: "white",
              transform: `translateY(${(j === 0 ? -t : 1 - t) * 110}%)` }}>{ROLL[k][0]}</div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// P-039 / combination C7: dim the world, keep the decision sharp, hold, explicit confirm, built success.
export const TrustMoment: React.FC = () => {
  const f = useCurrentFrame();
  const dim = ease(f, 10, 26), dlg = ease(f, 12, 28);
  const cx = interpolate(f, [52, 70], [880, 655], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const cy = interpolate(f, [52, 70], [930, 640], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const press = f >= 72 && f < 76 ? 0.95 : 1;
  const sent = f >= 78;
  const ring = ease(f, 78, 90), tick = ease(f, 86, 98), label = ease(f, 92, 102);
  return (
    <AbsoluteFill style={{ background: PAPER, fontFamily: FONT }}>
      <AbsoluteFill style={{ filter: `blur(${dim * 7}px)`, padding: 90 }}>
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <div key={i} style={{ height: 110, borderRadius: 26, background: "white", marginBottom: 26, display: "flex", alignItems: "center", padding: "0 34px", gap: 26 }}>
            <div style={{ width: 58, height: 58, borderRadius: 99, background: ["#f6c8b4", "#c9d8f3", "#d6efd9"][i % 3] }} />
            <div style={{ flex: 1, height: 20, borderRadius: 10, background: "#ececea" }} />
            <div style={{ width: 120, height: 20, borderRadius: 10, background: "#e2e2df" }} />
          </div>
        ))}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: `rgba(22,24,29,${0.55 * dim})` }} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ width: 640, height: 400, borderRadius: 40, background: "white", opacity: dlg, transform: `scale(${0.96 + 0.04 * dlg})`,
          display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", boxShadow: "0 50px 120px rgba(0,0,0,.35)" }}>
          {!sent ? (
            <>
              <div style={{ fontSize: 34, color: "#777" }}>Send to Ada</div>
              <div style={{ fontSize: 92, fontWeight: 700, color: INK, margin: "6px 0 36px" }}>₦48,200</div>
              <div style={{ display: "flex", gap: 22 }}>
                <div style={{ padding: "20px 46px", borderRadius: 99, background: "#efefec", fontSize: 32, color: INK }}>Cancel</div>
                <div style={{ padding: "20px 46px", borderRadius: 99, background: INK, fontSize: 32, color: "white", transform: `scale(${press})` }}>Confirm</div>
              </div>
            </>
          ) : (
            <>
              <svg width="130" height="130" viewBox="0 0 150 150">
                <circle cx="75" cy="75" r={68 * ring} fill={GREEN} />
                <path d="M44 78 L66 99 L108 55" stroke="white" strokeWidth="13" fill="none" strokeLinecap="round" strokeLinejoin="round"
                  strokeDasharray="100" strokeDashoffset={100 * (1 - tick)} />
              </svg>
              <div style={{ fontSize: 50, fontWeight: 700, color: INK, marginTop: 20, opacity: label }}>Sent</div>
            </>
          )}
        </div>
      </AbsoluteFill>
      {!sent && f > 40 && (
        <svg style={{ position: "absolute", left: cx, top: cy, opacity: ease(f, 40, 48) }} width="54" height="64" viewBox="0 0 27 32">
          <path d="M2 2 L2 26 L8 20 L13 30 L17 28 L12 18 L21 18 Z" fill={INK} stroke="white" strokeWidth="2" />
        </svg>
      )}
    </AbsoluteFill>
  );
};

// P-028: the same drop, two materials. Heavy = gravity, hard landing, one small bounce. Light = high drag, sway, tumble.
export const Material: React.FC = () => {
  const f = useCurrentFrame();
  const floor = 760;
  const tH = Math.max(0, (f - 10) / 30);
  let heavy = 120 + 0.5 * 2600 * tH * tH;
  if (heavy > floor) {
    const tl = tH - Math.sqrt((2 * (floor - 120)) / 2600); // time since landing
    heavy = floor - Math.max(0, 300 * tl - 0.5 * 2600 * tl * tl); // one small bounce
    heavy = Math.min(heavy, floor);
  }
  const tL = Math.max(0, (f - 10) / 30);
  const light = Math.min(120 + 240 * tL, floor);
  const landed = light >= floor;
  const sway = landed ? 0 : Math.sin(tL * 5.5) * 70 * Math.min(1, tL);
  const tilt = landed ? 0 : Math.sin(tL * 5.5 + 0.8) * 28;
  const label = { fontFamily: FONT, fontSize: 40, fontWeight: 700, color: "#f2efe8", position: "absolute" as const, bottom: 70, width: "100%", textAlign: "center" as const };
  return (
    <AbsoluteFill style={{ background: INK, flexDirection: "row" }}>
      <div style={{ flex: 1, position: "relative", borderRight: "2px solid #2a2d34" }}>
        <div style={{ position: "absolute", left: 270 - 55, top: heavy - 110, width: 110, height: 110, borderRadius: 99, background: "#f2b134", boxShadow: "inset -10px -12px 0 rgba(0,0,0,.18)" }} />
        <div style={{ position: "absolute", left: 60, right: 60, top: floor, height: 4, background: "#2f333b" }} />
        <div style={label}>Heavy</div>
      </div>
      <div style={{ flex: 1, position: "relative" }}>
        <div style={{ position: "absolute", left: 270 - 65 + sway, top: light - 80, width: 130, height: 80, borderRadius: 10, background: "#8fd3a8", transform: `rotate(${tilt}deg)` }} />
        <div style={{ position: "absolute", left: 60, right: 60, top: floor, height: 4, background: "#2f333b" }} />
        <div style={label}>Light</div>
      </div>
    </AbsoluteFill>
  );
};

// P-011 + P-005: three parallel phrases, same treatment; zoom-settle in, quick fade out; the third carries the payload.
export const Triplet: React.FC = () => {
  const f = useCurrentFrame();
  const words = ["Tap it.", "Hold it.", "Own it."];
  const STEP = 24;
  const i = Math.min(Math.floor(f / STEP), 2);
  const local = f - i * STEP;
  const inT = ease(local, 0, 14);
  const outT = i < 2 ? ease(local, STEP - 4, STEP, Easing.in(Easing.quad)) : 0;
  return (
    <AbsoluteFill style={{ background: i === 2 ? ACCENT : PAPER, alignItems: "center", justifyContent: "center" }}>
      <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 170, letterSpacing: -6, color: INK,
        opacity: inT * (1 - outT), transform: `scale(${1.15 - 0.15 * inT})` }}>{words[i]}</div>
    </AbsoluteFill>
  );
};
