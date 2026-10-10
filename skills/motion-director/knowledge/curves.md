# Curve vocabulary: what each shape means, with values per tool

Evidence base: tracked (L08 phone rise), energy-measured (23 refs, `corpus_shapes.py`), render-tested (T1–T3).
**Energy ≠ element curve.** Whole-frame energy merges overlapping moves and drifts toward "centred". Only claim a reference's curve if it was tracked.

## The move-type table (default starting point)
| Move type | Family | Why | Evidence |
|---|---|---|---|
| Entrance (element arrives) | **ease-out** (fast in, long settle) | Attention lands at once; the settle lets the eye catch it | L01 (expo-out, 69 % front-loaded), L08 tracked phone rise, L11 whip |
| Exit (element leaves) | **ease-in or a cut**, 30–50 % of the entrance duration | What's leaving doesn't deserve time | L01 flip out ≈100 ms, L08 fade-out ≈100 ms (P-005) |
| Hand-off (A becomes B) | **ease-in / exponential**, ends at full speed | The next scene does the settling; ease-out stalls (T1) | IG06 ×2, T1 |
| Camera push / pan, loops | **ease-in-out** | No abrupt start or stop; feels like a held camera | L02 dollies, IG05 |
| Data / physical object | **spring or gravity** | Mass makes data feel real (P-026, P-028) | IG09, IG11, L09 |

## Strength = brand personality
| Personality | Entrance curve | Typical duration @30fps |
|---|---|---|
| Snappy, decisive (fintech CTA, tools) | expo-out `cubic-bezier(0.16, 1, 0.3, 1)` | 10–18 f |
| Calm, weighty, premium | cubic ease-out `cubic-bezier(0.33, 1, 0.68, 1)` | 16–24 f |
| Playful (rounded shapes only, P-043) | spring `damping 12–14, stiffness 120–160` (slight overshoot) | settles ~20–30 f |
| Serious / safety-critical (payments, confirms) | ease-out, **no overshoot** | 14–20 f, then hold ≥ 1 s (P-039) |

None of the analysed product references show visible overshoot on UI. Overshoot is a deliberate exception, not a default.

## Tool translation
| Concept | Remotion | CSS / Framer Motion | DaVinci Resolve / Fusion |
|---|---|---|---|
| expo-out | `Easing.bezier(0.16,1,0.3,1)` | `cubic-bezier(0.16,1,0.3,1)` / `ease: [0.16,1,0.3,1]` | Spline editor: outgoing handle long and flat at the end key, near-vertical at the start key |
| cubic ease-out | `Easing.out(Easing.cubic)` | `cubic-bezier(0.33,1,0.68,1)` | the same, less extreme handles |
| ease-in (hand-off) | `Easing.in(Easing.cubic)` | `cubic-bezier(0.5,0,0.75,0)` | flat at the start key, steep at the end key |
| ease-in-out | `Easing.inOut(Easing.cubic)` | `cubic-bezier(0.65,0,0.35,1)` | "Smooth" keys (Shift+S in the Fusion spline editor) |
| spring, no overshoot | `spring({fps, frame, config:{damping:200}})` | `type:"spring", bounce:0` | no native spring: bake from Remotion or approximate with keys |
| exponential zoom | `scale = Math.pow(k, easeIn(t))` | the same in JS | scale keys on a log-looking curve, or a Fusion expression |

Resolve note: the free edition has the spline editor and Fusion. Verify any plugin or OpenFX effect is in your edition before specifying it.

## Stagger and holds (measured)
- Word-by-word build: **2–3 frames @30fps (~67–100 ms) per word** (L01). Slower gets tedious (P-002).
- Readable hold after a text settles: **≥ 0.4 s**; one-line claims ~0.5–0.6 s each in a triplet (L08).
- Hold before a hit: **4–8 frames** of stillness (L09, P-029).
- Swap during a blur whip: **~22 frames @60fps** from move start to sharp (L11, T2).
