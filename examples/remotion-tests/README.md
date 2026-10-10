# Remotion demos and render tests

The source for every GIF in the main README, plus render tests T1–T3 (see `skills/motion-director/knowledge/tests.md`). All designs are original placeholders.

```bash
npm install
npx remotion studio src/index.ts          # preview in the browser
npx remotion render src/index.ts FlipPay out/flip-pay.mp4
```

| Composition | Principle |
|---|---|
| `HandoffZoom-easeIn` / `-easeOut` / `Showcase` | Hand-offs speed up into the cut (P-012, P-013) |
| `BlurSwap` | Swap at maximum occlusion: motion blur (P-004) |
| `ProductWipe` | The product is the wipe (P-009) |
| `FlipPay` | Flip as a state change, fast out / slower in (P-004, P-005) |
| `TrustMoment` | Dim the world, spotlight the decision (P-039) |
| `SlotPill` | Morphing container (P-019) |
| `Material` | Material defines motion (P-028) |
| `WordBuild` | Emphasis in reading order (P-002, P-015) |
| `Triplet` | Repetition triplet (P-011) |
