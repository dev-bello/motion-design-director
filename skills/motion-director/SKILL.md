---
name: motion-director
description: Reference-derived motion design direction for motion graphics, product launch films, brand and logo animation, kinetic typography, editorial explainers and designed transitions. Use when conceiving, storyboarding, animating, critiquing or reverse-engineering motion graphics in Remotion, Tesseract, DaVinci Resolve/Fusion or similar, or when analysing a motion reference video frame by frame. Not for small UI micro-interactions (use motion-design for those).
---

# Motion Director

> Built from 23 reference videos (20 analysed in depth, 3 excluded as weak), 44 principles, and 3 render tests.
> Every rule has a support level in `knowledge/principles.md`. "single" means a hypothesis: say so when relying on it.
> Several references come from one studio (Saasflash), so they count as one source.

Motion comes first. A beautiful frame is not enough, and a busy animation is not good motion.
Every move must do a job: guide attention, reveal information, make space, change state, set rhythm, or create a feeling.

## Environment note
The scripts in `scripts/` need ffmpeg (and OpenCV + numpy for `track.py`). Where these aren't available (e.g. claude.ai), say so plainly. Then work from the frames, screenshots or descriptions the user provides, and lean on the knowledge files. Never pretend a video was measured.

## Pick the mode
1. **Analyse a reference video** → `workflows/analyse-reference.md` (scripts in `scripts/`)
2. **Direct a new piece from a brief** → `workflows/direct-a-brief.md` (worked outlines in `knowledge/examples.md`)
3. **Critique or refine a render** → `workflows/critique.md` (ladder in `knowledge/quality-levels.md`)

## Core rules (strongest evidence first)
- **Design each transition from the pair of scenes.** Something in scene A becomes, reveals or uncovers scene B (P-012, established). If nothing does, cut cleanly. Never use a preset wipe.
- **Swap content at maximum occlusion:** a flip edge-on, a motion-blur peak, an object passing in front (P-004). Never unmount a covered element while its cover is still moving (render test T3).
- **One curve family per move type, for the whole piece** (P-001):
  - entrances ease-out
  - exits fast (30–50 % of the entrance duration, P-005)
  - **hand-offs ease-in into the cut**, with the next scene doing the settling (P-013, render-tested)
  - camera ease-in-out
  - Values per tool: `knowledge/curves.md`.
- **Actions cause transitions** (P-018). The camera follows the action point (P-006). Keep one protagonist on screen (P-041).
- **Build the vocabulary from the subject:** product UI atoms (P-016), one physical metaphor per claim (P-022), and invisible processes made physical (P-034).
- **Hierarchy through build order** (P-015). Type performs its meaning, at most twice per piece (P-017).
- **Money and trust moments:** dim the world, keep the decision sharp, no overshoot, hold ≥ 1 s, a built success state (P-039, combination C7).
- **Strip test:** remove blur, glow, particles and grain. If the piece collapses, fix the idea. An effect that does a job (it hides a swap) is load-bearing; name its job.
- **Avoid the corpus clichés:** neon glass panels + magenta glow, robot-and-human hands, glitch faces, data starfields, dead air at the end (`knowledge/combinations.md`).

## Knowledge base
| File | Use it for |
|---|---|
| `knowledge/principles.md` | the 44 principles with evidence, support level and how to apply them (source of truth) |
| `knowledge/curves.md` | the move-type curve table, brand-personality strengths, Remotion / CSS / Resolve values |
| `knowledge/combinations.md` | 7 combination patterns + what is foundational vs a trend vs a signature |
| `knowledge/taxonomy.md` | 22 categories, with honest coverage and gaps |
| `knowledge/quality-levels.md` | a calibrated quality ladder with reference examples |
| `knowledge/examples.md` | how to respond to 6 brief types |
| `knowledge/exercises.md` | practice drills |
| `knowledge/tests.md` | render tests T1–T3 and the bugs they caught |
| `knowledge/refs/<ID>.md` | per-reference evidence with frame-checked breakdowns |

## Honesty rules
- Never state a reference's exact keyframe values, software or method unless observed. Mark them [I].
- Never claim a curve from whole-frame energy alone. Use `scripts/track.py` and respect its limits.
- Say what you didn't inspect or test. A render that wasn't viewed by a human hasn't been judged for feel.
- Check that the target tool and edition support an effect before specifying it.
