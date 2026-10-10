# Principle library

Each principle states: the claim, evidence (reference + tag), why it works, where it fails, and how to apply it.
Support levels: **single** (1 ref) · **repeated** (2–3 refs) · **established** (4+ refs, no unexplained counterexample).
Anything marked *single* is a hypothesis about the craft, not a rule yet.

**Source independence.** IG03, IG06, IG07, IG10, IG11 are confirmed **Saasflash** (logo outro or self-reference). IG01, IG08, IG09 are likely the same studio. Together they count as **one** source when judging support. Support levels below count independent sources.

## P-001 One easing personality per MOVE TYPE — *repeated* (revised)
- **Claim:** Each kind of move (entrance, exit, hand-off transition, camera move) gets one curve family and keeps it for the whole piece. The *choice* of family is a brand decision; the *consistency* is the craft.
- **Evidence:**
  - L01: expo-out, 69 % front-loaded [M]
  - L08: whole-frame energy 73 % centred [M], **but the tracked hero move (phone rise) is ease-out [M-tracked]**. Energy shapes overstate ease-in-out when moves overlap.
  - IG06: entrances centred, hand-offs back-loaded [M]
  - Corpus check: no single family dominates across 23 refs [M] (tools/corpus_shapes.py)
- **Revision note:** The first version ("use expo-out") was L01-specific and is withdrawn.
- **Why:** Viewers read consistency as intention, and the curve becomes part of the brand.
- **Fails when:** Uniformity flattens a climax, so break it deliberately once (see P-014).
- **Apply:** Write a curve table before animating: entrance = X, exit = Y, hand-off = Z, camera = W. Entrances default to ease-out (both tracked/measured product refs agree). The *strength* is the brand choice: expo-out = snappy and decisive (L01); cubic ease-out = calmer, weightier (L08). Reserve ease-in-out for camera moves and loops.
- **Measurement caveat:** curve claims from `bursts.py` are whole-frame proxies. Only `track.py` measures a single element's curve.

## P-002 Deliver emphasis in reading order — *single*
- **Claim:** Building a line word by word, with emphasis encoded in weight and tint, makes the emphasis land at the moment it is read.
- **Evidence:** L01 headlines [O].
- **Fails when:** The stagger is too slow (>~100 ms per word) or lines are long, which makes the build tedious.
- **Apply:** Stagger 2–3 frames at 30 fps. Use a short fade, with or without a small rise. Keep size constant and let weight carry the emphasis.

## P-003 Space-making motion — *single*
- **Claim:** The strongest 3D or camera moves create room for the next idea.
- **Evidence:** L01 6.1 s, where the dashboard tilts back and the headline fills the gap [O].
- **Apply:** Before animating a move, name what will occupy the space it frees. If nothing does, question the move.

## P-004 Swap content at the moment of maximum occlusion — *repeated*
- **Claim:** Any moment where the viewer can't read the content (a flip edge-on, a motion-blur peak, an object passing in front) is where to swap state. The change then reads as physical continuity, not a cut.
- **Evidence:**
  - L01 card flip, swap at 90° [O]
  - L11 vertical whip, swap at blur peak [O]
  - L08 phone passing over text [O] (related, P-009)
- **Apply:** Find the frame of peak velocity or occlusion and switch content on exactly that frame. Make the exit fast and the entry slower (P-005).

## P-005 Asymmetric timing: fast out, slower in — *repeated*
- **Claim:** Exits should be quicker than entrances, because attention belongs to what is arriving.
- **Evidence:**
  - L01: flip ≈100 ms out vs ≈270 ms in; headlines cut out but built in [O]
  - L08: word fade-out ≈100 ms vs zoom-settle in ≈330–500 ms [O]
- **Apply:** Start with exits at 30–50 % of the entrance duration.

## P-006 The camera follows the point of action — *single*
- **Evidence:** L01 URL typing, where the frame tracks the caret and then reveals the whole bar [O]; L11 push-in on the slider during the cursor drag [O]. → *repeated*
- **Apply:** During input or cursor sequences, keep the action point stable on screen, then pull back to give context.

## P-007 The brand mark is the agent of the reveal — *single*
- **Evidence:** L01 end card, where the mark's travel writes the wordmark [O].
- **Apply:** Drive the wordmark's mask from the mark's position, so both share one curve.

## P-008 Constant environment, changing foreground — *single*
- **Evidence:** L01, where the gradient background is unchanged for 21 s [O].
- **Fails when:** The story needs a change of place or mood. Then the environment change *is* the transition.

## P-009 Product-as-wipe — *single* (see also P-012)
- **Claim:** The hero object's own entrance removes the previous message by passing over it, so the claim is replaced by its proof.
- **Evidence:** L08 7.5–9.0 s: the phone rises over "Send it" [O].
- **Apply:** Place the text in the path of the product's travel. Don't animate the text out, and **don't unmount it while the cover is moving**: render test T3 popped the text twice when it was removed by frame count or box position.

## P-010 Polarity cuts — *single*
- **Claim:** Alternating light and dark backgrounds on hard cuts separates two kinds of content (claim vs product) and creates a pulse without any transition effect.
- **Evidence:** L08, 4 cuts, every one flipping polarity [O/M]; L11, polarity flips on whips [O]. → *repeated*
- **Fails when:** Cuts are frequent (more than ~1 per second), which makes the flicker tiring. *Unverified.*

## P-011 Repetition triplet — *single*
- **Claim:** Three parallel phrases with identical treatment build a rhythm, and the third carries the payload.
- **Evidence:** L08 "Tap it / Spend it / Send it" [O].

## P-012 The outgoing scene constructs the incoming one — *established*
- **Claim:** The strongest transitions use an element of the current scene to become, reveal or uncover the next one, carrying continuity through a shared shape or colour.
- **Evidence:**
  - IG06: the "i" dot grows into the dark field [O]; the colour card expands into the cream background [O]
  - L08: the product wipes the claim [O]
  - L01: the logo mark writes the wordmark [O] (weaker form)
  - L04: the whole film is one chain (send arrow → bubble tail; pill → end-card field) [O]
- **Apply:** List the elements in scene A whose colour or shape matches scene B's background or hero. Pick one and grow, move or rotate it to become B. Choose the zoom target before animating.
- **Fails when:** The bridge element is meaningless. A random shape used as a wipe is just a preset.

## P-013 Hand-offs accelerate into the cut — *single source + controlled render test (T1)*
- **Claim:** A transition that hands off to a new scene should end at speed (ease-in or exponential). The incoming scene does the settling. Ease-out on a hand-off makes it stall right at the moment of change.
- **Evidence:** IG06 card expand (peak at 0.72) and glyph zoom (accelerating scale) [M/O]. **Render test T1:** the same zoom with ease-out reaches full frame halfway and then sits ~370 ms on a flat field before the next scene. The predicted stall is reproduced (knowledge/tests.md).
- **Apply:** Exponential scale for zooms (`Math.pow(k, easeIn(t))`). Start the incoming scene's entrance on the same frame the hand-off ends.

## P-014 Change the edit rhythm before the resolution — *single*
- **Claim:** Switching from continuous motion to staccato cuts (or the reverse) right before the payoff signals "we're arriving".
- **Evidence:** IG06 material montage, ~0.5 s cuts after ~27 s of flowing moves [O/M].

## P-015 Build order encodes hierarchy — *repeated*
- **Claim:** The order in which parts appear tells the viewer what matters most.
- **Evidence:**
  - IG06: "SF" initials first, held, then the wordmark grows outward [O]
  - L01: emphasis words arrive in reading order (P-002) [O]

## P-016 Build the motion vocabulary from the product's own UI atoms — *single (strong)*
- **Claim:** If every transition is made from the product's real components (bubble, button, tick, ring), the film is unmistakably that brand even with the logo hidden, and the motion teaches the UI.
- **Evidence:** L04 throughout [O]. Partial: L01 (the cursor and cards drive the scenes) [O].
- **Apply:** Inventory 4–8 UI atoms before storyboarding. Each transition must be built from one of them. Reject any shape that isn't in the inventory unless it has a stated reason.

## P-017 Type performs its meaning — *repeated*
- **Claim:** One deliberate typographic intervention tied to a word's meaning (stretching "long", glasses over the "oo" in "look") is memorable *because* it's rare.
- **Evidence:** L04 "loooong" [O]; IG06 glasses glyph and hover-turns-orange on "shades" [O].
- **Fails when:** It's applied to every word, which turns it into decoration.
- **Apply:** At most one or two per piece. Pick the word whose meaning is physical (long, fast, split, grow).

## P-018 Cause → effect: an action triggers the transition — *repeated*
- **Claim:** When an on-screen action (click, tap, hover) causes the scene change, the edit feels inevitable rather than arbitrary.
- **Evidence:** L04 send click → bloom → bubble [O]; L01 click "Review deposit" → flip → success [O]; IG06 hover → "shades" → colour cards [O].
- **Apply:** Put the transition origin exactly at the action point. Add a short anticipation (a press, scale-down or wind-up rotation) before the effect.

## P-019 A morphing container keeps the anchor while content changes — *single*
- **Claim:** A container (pill, card) that resizes to fit new content lets the eye stay put while information swaps.
- **Evidence:** L04 "Someone's [label]": the pill width animates per word with a slot-roll inside [O].
- **Apply:** Measure each label's width and interpolate the container width on the same curve as the text roll. Re-centre the full phrase.

## P-020 Loop-ready ending for social — *single*
- **Claim:** If the last frame matches the first, autoplay loops seamlessly and viewers watch twice.
- **Evidence:** L11 [O].
- **Apply:** Design the end card to resolve back into frame 1. Keep the CTA in the middle of the loop, not on the last frame.

## P-021 One dominant axis of travel — *single (+ partial)*
- **Claim:** Using one direction for most transitions (vertical = scrolling) makes the whole film feel like one continuous surface.
- **Evidence:** L11 vertical whips [O]; L08 vertical phone rise and sink [O] (partial).
- **Apply:** Pick the axis from the product (vertical for mobile feeds, horizontal for timelines or carousels). Break it once, deliberately.

## P-022 One visual metaphor per narrated claim — *single (editorial mode)*
- **Claim:** In voiceover explainers, each claim gets one concrete physical image (seesaw = supply/demand, shutter = closing a business). The viewer understands from the picture before the sentence ends.
- **Evidence:** IG09 throughout [O].
- **Apply:** Write the script, then a "metaphor column" next to each clause. Reject any clause that has no image. Prefer objects with a built-in motion (things that tip, fill, close, fall).

## P-023 A restricted palette unifies mixed media — *single*
- **Claim:** Desaturating all found footage and reserving one accent colour for the *concept* makes memes, archival photos and 3D renders feel like one designed piece.
- **Evidence:** IG09: grayscale media, orange = concept, red used once for danger [O]. Related: L08 one green, IG06 one orange (brand pieces with one accent) [O].
- **Apply:** Palette = 2 neutrals + 1 accent (+ 1 alarm colour used at most once).

## P-024 A recurring motif as a structural callback — *single*
- **Claim:** Bringing back the same shape (IG09's orange sun) at key moments turns a list of scenes into an argument ("again… and again").
- **Evidence:** IG09, 3 appearances [O].

## P-025 In cut-driven voiceover explainers, cut on clause starts — *single source, measured, scoped*
- **Claim:** In explainers built from discrete designed scenes, cuts and state changes land on the first syllable of a new clause (0–80 ms after the spoken onset).
- **Evidence (median cut→word offset vs chance) [M]:**
  - IG09: 40 vs 95 ms; 17/25 cuts on clause starts
  - IG01: 58 vs 104 ms; 20/34 on clause starts
  - (both from the same studio family)
- **Counterexamples [M]:**
  - IG02, a dense archival montage: 87 vs 98 ms, no sync
  - IG08, mostly continuous moves: 90 vs 87 ms, no sync
  - IG05, a cinematic trailer: 220 vs 380 ms, looser
  - IG03 and IG11, continuous-camera explainers: almost no cuts to sync
- **Scope:** applies to designed-scene explainers only. Montage and trailers cut to music or mood. Continuous-camera explainers change state *inside* moves, so time those changes to clause starts instead.
- **Apply:** Transcribe with word timestamps (`whisper-cli -ml 1 -ocsv`). Drive scene starts from those timestamps in code.

## P-026 Data obeys physics — *single*
- **Claim:** Charts that tip, roll, rise and fall communicate market dynamics emotionally, not just numerically.
- **Evidence:** IG09 seesaw, rollercoaster line [O].
- **Apply:** Give data elements mass. Use springs for balance or tipping and gravity for collapses.

## P-027 Literalise the headline's verb — *single*
- **Claim:** The hero visual makes the copy literally true ("bring your money to life" → money gets up and dances; "turn your money on" → a physical ON button).
- **Evidence:** L09 [O]. Related: IG01's Venn diagram "falls apart" (shatters) [O].
- **Apply:** Underline the verb in the headline and storyboard it as a physical event.

## P-028 The material defines the motion — *single (strong)*
- **Claim:** The same choreography reads completely differently by material: heavy things stream down and pile, light things swirl, flutter and drift. Pick the material for the feeling, then let physics set the motion.
- **Evidence:** L09 coin character vs bill character [O].
- **Apply:** Decide mass and drag first. Heavy = short falls, hard stops, little drift. Light = slow fall, high drag, overshoot in rotation.

## P-029 Hold before the hit — *repeated*
- **Claim:** A short stillness (~4–8 frames) before an eruption or reveal sells causality and makes the hit stronger.
- **Evidence:** L09 coin pile, ~5 frames still before erupting [O]; L04 wind-up rotation before the bloom (anticipation) [O].

## P-030 Focus by elimination — *single*
- **Claim:** To isolate one item, remove everything else and leave the hero in place, rather than zooming the hero.
- **Evidence:** L07, the benefit tiles shrink away and "Lounges" remains [O].

## P-031 Colour-field chaptering — *single*
- **Claim:** Changing the background hue per section chapters a piece without cuts or titles.
- **Evidence:** L06, a blob hue per feature [O]. Related: L08 and L11 polarity (P-010).

## P-032 Two-tier text — *repeated (one studio)*
- **Claim:** In voiceover pieces, a small running subtitle carries completeness (and sound-off viewing), while a large display keyword is typeset into the scene for meaning. They're never the same size.
- **Evidence:** IG01, IG03, IG09, IG10 [O]; IG02 (another studio) also uses subtitle + hand-written keywords [O]. → 2 independent sources.

## P-033 Participation hook in the first 3 seconds — *single*
- **Evidence:** IG01: "would you rather" + an on-screen countdown timer [O].

## P-034 Make invisible processes physical, one transformation per step — *single source (several pieces)*
- **Claim:** For technical explainers, map each step of a process to one physical action (compress = squeeze a column; pixels = a grid overlay; "the model sees" = a spotlight cone; remove syntax = brackets fly off).
- **Evidence:** IG03, IG08, IG11 [O].
- **Apply:** List the steps, give each one a verb, and choose an object that does that verb.

## P-035 Counters for scale and comparison — *repeated*
- **Evidence:** IG03 odometer to 2.3 billion; IG08 character/token counters; IG11 an IP address ticking [O]. L01 timer reset / goal slider "3h → 7h45" [O].
- **Apply:** Roll numbers with an ease-out and land on the final value with a hold. Use tabular (monospaced) digits so the width doesn't jitter.

## P-036 Material texture on UI shapes adds authorship — *single*
- **Evidence:** IG07 brush-stroke pills, marker underlines [O].

## P-037 Anthropomorphise the abstract, sparingly — *single*
- **Evidence:** IG07 googly eyes on a cloud of model names [O].

## P-038 Show input and output together — *single*
- **Evidence:** IG08 raw markdown ↔ rendered preview update together [O].

## P-039 Dim the world to spotlight the critical decision — *repeated*
- **Claim:** At a safety- or money-critical moment (confirm payment, grant access), darken and blur everything except the decision.
- **Evidence:** IG10 "Confirm payment of $2,997?" spotlight [O]; IG02 twin permission dialogs with circled buttons [O].
- **Apply (fintech):** Use it for the approval or confirm step in any payment flow you depict, and hold it ≥1 s. Never fake-click "Confirm" fast. Trust comes from showing the user is in control.

## P-040 Turn the technical problem into a felt everyday consequence — *single*
- **Evidence:** IG11, no signal → a pizza order fails [O].

## P-041 Keep one protagonist object on screen — *repeated*
- **Evidence:** IG11 the phone, the whole film [O]; L04 the chat UI atoms throughout [O]; L01 the product card [O].

## P-042 Demonstrate a principle by animating one parameter — *single*
- **Evidence:** IG02 corner radius ↑ turns a threatening robot face into a friendly one [O].
- **Apply:** For "before / after" or "why X works", keep everything fixed and animate one variable on screen.

## P-043 Shape language pre-sets how motion is read — *single (+ design canon)*
- **Claim:** Round shapes read safe and friendly; square or sharp shapes with red read as a threat. A bounce on a sharp red object reads as aggressive; the same bounce on a round, soft object reads as playful.
- **Evidence:** IG02's thesis + demo [O]. Consistent with L04 (round bubbles, friendly) and L09 (round button) [O].

## P-044 Genre grammar must match the size of the claim — *single (negative example)*
- **Claim:** Cinematic trailer grammar (letterbox, dolly, volumetric light, space) signals historic importance. On a small product it reads as inflated, and on a vague claim it hides the lack of substance.
- **Evidence:** IG05 [O]. Contrast: L11 (a 13 s, honest, fast UI piece).

## Cross-corpus anti-patterns (seen, measured, avoid)
- **Dead air at the end:** L02 (≈8 s black), IG01 (≈7 s), IG05 (≈4 s). Always trim and check the last frame.
- **"AI" visual clichés:** a glowing isometric chip, neon rims on tilted glass panels, robot-and-human hands reaching (IG05, IG08), glitch faces, data starfields (L02, IG05).
- **Low-contrast captions** on pale gradients (L05).
- **Repeating one beat pattern 10+ times** without escalation (L12).
- **Shock imagery as a joke** (IG01 "Wasted" overlay; IG04).
