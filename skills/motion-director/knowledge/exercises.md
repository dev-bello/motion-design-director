# Exercises: make the principles actionable

Each one isolates a skill. Build it in Remotion (`examples/remotion-tests/` in the repo is a ready project), render it, then inspect the render with `strip.sh` / `track.py` before judging it. T1–T3 in `knowledge/tests.md` are worked examples.

1. **One shape, four personalities.** A 120 px square travels 600 px. Make four versions: expo-out 14 f, cubic ease-out 22 f, spring with overshoot (damping 12), ease-in-out 30 f. Write one word per version describing how it feels, then check it against curves.md.
2. **Five transitions between the same two scenes.** Scene A: a headline on cream. Scene B: a product card on dark. Build a hard cut with polarity flip (P-010), a bridge element (P-012), an occlusion wipe (P-009), a blur-masked swap (P-004) and focus by elimination (P-030). Rank them for *this* pair and explain why.
3. **Hand-off curve A/B (done as T1).** Repeat it with a card expanding to become the background instead of a glyph.
4. **Three hierarchy strategies for one line.** "Get paid the same day." Build (a) word by word in reading order, (b) the key word first and the rest around it (P-015), (c) everything static except a weight change sweeping across (IG06). Which serves a payments brand best?
5. **Same claim, three metaphors.** "Your money is protected until delivery." Storyboard three physical metaphors (P-022). Kill any that a competitor could use unchanged.
6. **No-effects piece.** 8 seconds, 3 elements, flat colour, no blur, no glow, no particles. It must still have a clear idea and a rhythm change.
7. **Re-implement the same principle a different way.** Do P-004 (swap at occlusion) once as a flip and once as a blur whip. Compare the swap frames.
8. **Trust moment (C7).** Build the confirm-payment beat: the world dims, the dialog stays sharp, a hold of ≥ 1 s, an explicit confirm, a built success state. Then critique it with workflows/critique.md.
9. **Critique and fix.** Take L12's caption → phone loop. Restructure it into three acts with different entrances (see refs/L12.md fix list), render it, and compare.
