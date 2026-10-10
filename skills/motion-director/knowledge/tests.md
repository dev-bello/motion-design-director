# Render tests: do the principles hold when built?

Project: `examples/remotion-tests/` in this repo (Remotion 4.0.534). Render with `npx remotion render src/index.ts <CompositionId> out/<name>.mp4`. Each render was inspected with the same tools used on the references (frame strips, tracker). These are original placeholder designs, not copies.

**What "tested" means here:** the render was built, inspected frame by frame and measured. **Human judgement of feel has NOT been done.** That needs the user to watch the renders.

## T1 — Hand-off zoom: ease-in vs ease-out (P-012, P-013)
- Build: "Think" with a square orange dot over a dotless ı. The layer scales exponentially (×90) around the dot over 22 frames @30fps; the dot's colour becomes the next scene's background, and "Next idea." settles in with an ease-out.
- **Bug found by the test:** the first render used a guessed `transformOrigin` (540,470). The real dot centre, measured from the render, is (542.5,442.5). A 27 px error × 90 zoom pushed the dot off-frame, so the hand-off never happened and the cut went from blank cream to orange. **Lesson → the skill:** measure the zoom target's centre from a rendered frame. Never estimate it from CSS layout.
- Result after the fix [O, frame strips]:
  - **ease-in:** the text barely grows for ~11 frames, then accelerates; the dot fills the frame on the last zoom frame; the incoming text starts immediately. Continuous energy through the cut.
  - **ease-out:** the dot fills the frame by about frame 11 of 22, then ~11 frames (~370 ms) of flat orange with nothing happening before the next scene. **This is the stall P-013 predicts.**
- Verdict: **P-013 supported by a controlled test** (one variable changed). Not yet judged by a human viewer.

## T2 — Blur-masked content swap (P-004)
- Build: a card scrolls 900 px upward over 22 frames @60fps with expo-out. A vertical SVG Gaussian blur is proportional to per-frame velocity. The content switches when progress passes 0.5 (≈ peak velocity for expo-out).
- Result [O]: the old and new content are both unreadable during the switch frames. The card is sharp again ≈22 frames after the move starts, which matches the L11 measurement (≈370 ms).
- Note: the card stays slightly soft while visually almost still (the blur tail of expo-out). It's acceptable, and it matches the reference. For crisper results, cap the blur when velocity < ~8 px/frame.
- Verdict: **works as specified.**

## T3 — Product-as-wipe (P-009)
- Build: "Pay it." at the upper third; a phone rises 1150 → 120 px over 54 frames @60fps with `Easing.bezier(0.25,0.6,0.4,1)` (from the L08 tracked fit).
- **Bug found by the test, twice:** removing the text on a frame count, and then on a box-top check, both popped the text while glyph tops were still visible. The letter shapes sit below the text box's top edge. **Fix:** never remove the text; layering alone does the exit.
- **Lesson → the skill:** occlusion exits mean you never unmount the covered element while the cover is still moving. If you must unmount, test it on the frames.
- Tracker on my own render: it correctly identifies a front-loaded ease-out. **But the fitted bezier values (0.40,1.00,0.90,0.90) differ from the designed curve (0.25,0.6,0.4,1)**, because the first ~19 frames (phone partly off-screen) were dropped and the move was renormalised over the visible part only.
- **Tool calibration → the skill:** `track.py` reliably finds the curve *family* and the peak position. Exact bezier values are only trustworthy when the whole move is visible on screen. The L08 bezier is therefore approximate (and marked so).

## T4 — Tracker on a rotating element (L01 logo mark)
- Failed: confidence < 0.6 on all moving frames (the mark rotates and blurs). The tool handles translation only; rotation and scale need a different method (feature matching or manual keyframe reading).

## Not tested yet
- Word stagger rhythms (P-002), the morphing container (P-019), focus by elimination (P-030), dim-to-spotlight (P-039), springs/overshoot, sound sync.
