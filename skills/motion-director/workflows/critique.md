# Workflow: critique and refine a render

Never critique from memory of the code. Inspect the actual render with the analysis tools (`workflows/analyse-reference.md`), the same way as a reference.

## 0. Place it on the quality ladder
Use `knowledge/quality-levels.md` (basic → strong professional → exceptional → outstanding), with reference examples. Say which level and why in one line before the detailed fixes.

## 1. Measure first
- Run `analyze.sh` + `bursts.py` on the render.
- Compare the burst shapes against the motion-system table from the brief. Does each move type keep its curve family (P-001)?
- Strip every transition at native frame rate. Find the swap frame. Is it hidden by occlusion (P-004)?

## 2. Score each dimension: 1–5, with evidence, and a fix for anything ≤3
| Dimension | Question | Typical fixes |
|---|---|---|
| Idea | Is there one ownable idea? Would it survive with the effects removed? | Rework the concept, not the effects |
| Clarity | One focal point per moment? Can a first-time viewer read every hold? | Lengthen holds to ≥0.4 s; remove competing motion |
| Timing | Exits faster than entrances? Holds before key reveals? | Cut exits to 30–50 % of the entrance; add 6–10 f of stillness before the hero move |
| Easing | Consistent per move type? Hand-offs end at speed? | Swap the hand-off to ease-in; unify the entrance curve |
| Transitions | Built from a bridge element? Any preset wipes? | Replace the wipe with a bridge (P-012) or a clean cut |
| Hierarchy | Does build order match importance (P-015)? | Reorder the stagger: emphasis first or in reading order |
| Typography | Legible during motion? Any decorative-only animation? | Animate per word, not per letter, for body text; cut any decoration that has no meaning |
| Vocabulary | Is every shape from the inventory (P-016)? | Delete the foreign shapes |
| Rhythm | Is there a deliberate change before the end (P-014)? Any flat stretches? | Insert a staccato beat or a held pause |
| Sound | Does audio add weight where motion lands? Is there silence where it should be calm? | Add or remove specific hits; no blanket whooshes |
| Polish | Aliasing, jitter, sub-pixel crawl on text, colour banding, a missing motion blur on fast moves | Fix at the source; check at 1× scale on a phone |

## 2b. Render-level checks (each one caught a real bug in testing, see knowledge/tests.md)
- **Zoom targets:** measure the anchor point from a rendered frame. A 27 px error at ×90 zoom sends the target off-screen (T1).
- **Occlusion exits:** never unmount the covered element while the cover is moving (T3). Check every swap frame at native fps.
- **Tail:** no black or dead frames at the end (L02, IG01, IG05).
- **Legibility:** look at the frame at phone size (1080 px wide shown at ~390 pt). UI text inside tilted phones is usually unreadable (L12, IG10).

## 3. Strip test (mandatory)
Mentally (or literally) remove blur, glow, particles and grain.
- If the piece collapses, the idea is too weak. Say so plainly.
- Exception: an effect that does a job (L11's blur hides content swaps) is load-bearing, not decorative. Name its job.

## 4. Output format
For each issue:
`[timecode] what's wrong → why it matters → exact change (element, property, frames, curve)`

Bad feedback: "make it smoother".
Good feedback: "[02:14] the card's exit takes 18 f and competes with the incoming headline → cut the exit to 6 f with ease-in, and start the headline at f+4."
