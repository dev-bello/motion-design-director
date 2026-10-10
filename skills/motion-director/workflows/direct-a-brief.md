# Workflow: direct a new motion piece from a brief

Work through these in order. Don't animate anything until step 6 is written down.
Principle IDs (P-0xx) point to `knowledge/principles.md`. Check their support level before leaning on them.

## 1. Mode
Decide which of these the piece is, because each has a different quality bar:
- **Launch / product film** (L01, L08, L11, L04). The bar is motion craft: precise curves, designed transitions, one focal point at a time.
- **Brand identity film** (IG06). The bar is the design argument: the film explains *why* the identity looks the way it does.
- **Editorial explainer with voiceover** (IG09). The bar is ideas per second: one visual metaphor per claim, with the edit following speech.

## 2. Communication objective
- One sentence saying what the viewer should know or do at the end.
- One word for what they should feel.

## 3. Central idea, before any visuals
Write 3 genuinely different concepts, one line each. For each, answer:
- What is the single image or behaviour that would make this memorable?
- What would be lost if the motion were removed?
- Is it ownable by this brand, or could any brand use it?

Pick one, and write down why in one line.

## 4. Vocabulary inventory (P-016, P-023)
- **Product mode:** list 4–8 real UI atoms (buttons, cards, bubbles, icons). Transitions may only be built from these.
- **Editorial mode:** write the script with a metaphor column, one physical image per clause (P-022).
- **Palette:** 2 neutrals + 1 accent (+ 1 alarm colour used at most once).
- **Type:** one family. Hierarchy comes from weight and colour before size (P-002).

## 5. Motion system: write it as a table before animating (P-001)
| Move type | Curve family | Duration (@30fps) | Notes |
|---|---|---|---|
| Entrance | expo-out (snappy) **or** ease-in-out (weighty) — one choice | 10–20 f | Type: stagger 2–3 f per word |
| Exit | fast, 30–50 % of the entrance duration (P-005) | 3–6 f | Often just a cut or fade |
| Hand-off transition | **ease-in / exponential**, ends at speed (P-013) | 12–24 f | The incoming scene does the settling |
| Camera / push | follows the action point (P-006) | — | One dominant axis (P-021) |

Values and per-tool translations: `knowledge/curves.md`. Combination patterns to pick from: `knowledge/combinations.md`. Money/trust moments: C7 is mandatory for payment products.

## 6. Transition plan: design each one from the pair of scenes (P-012)
For every A → B, fill in:
- **Bridge element:** what in A becomes, reveals or uncovers B? (a dot → field, a card → background, the product → wipe, a button → bloom)
- **Swap moment:** where is the occlusion frame? (a flip at 90°, blur peak, an object passing in front) (P-004)
- **Cause:** is there an on-screen action that triggers it? (P-018)
- If no bridge exists, use a hard cut, ideally with a polarity flip (P-010). **Never a generic preset wipe.**

## 7. Rhythm map
- Plan the beats on a timeline: idea → hold → transition.
  - Holds ≥ 0.4 s for anything the viewer must read.
  - Launch films: ~1–2 s per idea.
  - Explainers: ~2.5 s per clause, cut on clause starts (P-025).
- Plan one deliberate rhythm change before the resolution (P-014).
- Decide the ending: a CTA hold, or a loop back to frame 1 (P-020).

## 8. Sound role
- **Voiceover piece:** timestamps drive the edit.
- **Music-only piece:** don't claim or force beat sync unless you've decided it (no reference so far shows measurable beat-locked cuts).
- Mark the moments where a sound effect would add weight (a click, a flip, an impact). Leave the rest silent.

## 9. Implementation plan
- Pick the tool per scene (Remotion for UI/type/data; Tesseract over footage; Resolve for finishing).
- Check that every effect you specified is supported in that tool and edition before promising it.
- True 3D / simulation (L09-class) is not achievable in Remotion, CSS or Tesseract alone. Plan a pre-rendered 3D asset or change the idea.
- Licensing: Remotion needs a paid company licence above a small team size. Check the current terms before using it for a commercial client.
- List assets: UI captures (sharp, at 2× resolution), fonts, product renders.

## 10. Quality criteria
Write 3–5 pass/fail checks for this specific piece, then run `workflows/critique.md` on the render.
