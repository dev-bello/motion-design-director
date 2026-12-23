# Principles: the evidence library

This is the source of truth behind the other chapters. Look something up here when you need to know **how sure we are**, or when two rules seem to disagree. You do not need to read it from start to end.

**Each principle says:** the claim, the evidence, why it works, where it fails, how to use it.

**How sure:** *single* (one reference: a hypothesis) · *repeated* (two or three independent ones) · *established* (four or more, no unexplained counterexample).

**What kind of evidence:** [M] measured · [O] seen on frames · [P] stated in a maker's prompt · [R] learned in real review rounds · [C] craft canon, long taught, not measured here · [tested] checked with our own renders.

**References:** `L01` to `L12` and `IG01` to `IG11` are the first set, `01` to `33` the second (`refs/01-33.md`). One maker counts once, however many films: IG03, IG06, IG07, IG10 and IG11 are one studio, and IG01, IG08 and IG09 probably the same one. 01 and 08 share a template. 26 to 29 are one team, and 30 and 31 one person.

## Index

| About | Principles |
|---|---|
| Easing, timing, rhythm | 001, 005, 013, 014, 029, 049, 057, 066, 067 |
| How scenes connect | 004, 009, 010, 012, 018, 021, 047, 048, 053, 055, 056, 061, 069 |
| Frame, colour, light | 008, 023, 031, 036, 043, 054, 064, 065 |
| Type | 002, 011, 015, 017, 019, 032, 052, 060, 065 |
| Camera, depth, real rooms | 003, 006, 059, 070 |
| Product and interface | 016, 030, 038, 039, 041, 058, 062, 074 |
| Explaining, data | 022, 026, 034, 035, 037, 040, 042, 072 |
| Physics, material | 026, 027, 028, 063 |
| Voice, people, sound | 025, 032, 033, 066, 068, 073 |
| Brand, logo | 007, 016, 024, 044 |
| Working method, safety | 045, 046, 050, 051, 071 |

## P-001 One easing personality per MOVE TYPE — *repeated* (revised)
- **Claim:** Each kind of move (entrance, exit, hand-off transition, camera move) gets one curve family and keeps it for the whole piece. The *choice* of family is a brand decision; the *consistency* is the craft.
- **Evidence:**
  - L01: expo-out, 69 % front-loaded [M]
  - L08: whole-frame energy 73 % centred [M], **but the tracked hero move (phone rise) is ease-out [M-tracked]**. Energy shapes overstate ease-in-out when moves overlap.
  - IG06: entrances centred, hand-offs back-loaded [M]
  - No single family dominates. In 31 films, 440 moves longer than a quarter of a second: 46% peak in their first 40%, 27% in the middle, 28% in the last 40% [M]
- **Revision note:** The first version ("use expo-out") was L01-specific and is withdrawn.
- **Why:** Viewers read consistency as intention, and the curve becomes part of the brand.
- **Fails when:** Uniformity flattens a climax, so break it deliberately once (see P-014).
- **Apply:** Write a curve table before animating: entrance = X, exit = Y, hand-off = Z, camera = W. Entrances default to ease-out (both tracked/measured product refs agree). The *strength* is the brand choice: expo-out = snappy and decisive (L01); cubic ease-out = calmer, weightier (L08). Reserve ease-in-out for camera moves and loops.
- **Measurement caveat:** curve claims from `pulse.py` are whole-frame proxies. Only `track.py` measures a single element's curve.

## P-002 Deliver emphasis in reading order — *single*
- **Claim:** Building a line word by word, with emphasis encoded in weight and tint, makes the emphasis land at the moment it is read.
- **Evidence:** L01 headlines [O].
- **Fails when:** The stagger is too slow (>~100 ms per word) or lines are long, which makes the build tedious.
- **Apply:** Stagger 2–3 frames at 30 fps. Use a short fade, with or without a small rise. Keep size constant and let weight carry the emphasis.

## P-003 Space-making motion — *single*
- **Claim:** The strongest 3D or camera moves create room for the next idea.
- **Evidence:** L01 6.1 s, where the dashboard tilts back and the headline fills the gap [O].
- **Apply:** Before animating a move, name what will occupy the space it frees. If nothing does, question the move.

## P-004 Swap content at the moment of maximum occlusion — *established*
- **Claim:** Any moment where the viewer can't read the content (a flip edge-on, a motion-blur peak, an object passing in front) is where to swap state. The change then reads as physical continuity, not a cut.
- **Evidence:**
  - L01 card flip, swap at 90° [O]
  - L11 vertical whip, swap at blur peak [O]
  - L08 phone passing over text [O] (related, P-009)
  - 05: every change of content happens inside a blur of 3 to 4 frames [M]; 11: a tile changes its skin exactly edge-on [O]; 24: the picture changes while everything is out of focus [O]
- **Apply:** Find the frame of peak velocity or occlusion and switch content on exactly that frame. Make the exit fast and the entry slower (P-005).

## P-005 Asymmetric timing: fast out, slower in — *repeated*
- **Claim:** Exits should be quicker than entrances, because attention belongs to what is arriving.
- **Evidence:**
  - L01: flip ≈100 ms out vs ≈270 ms in; headlines cut out but built in [O]
  - L08: word fade-out ≈100 ms vs zoom-settle in ≈330–500 ms [O]
- **Apply:** Start with exits at 30–50 % of the entrance duration.

## P-006 The camera follows the point of action — *repeated*
- **Evidence:** L01 URL typing, where the frame tracks the caret and then reveals the whole bar [O]; L11 push-in on the slider during the cursor drag [O]; 22 the camera travels with the red dot [O].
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

## P-010 Polarity cuts — *repeated*
- **Claim:** Alternating light and dark backgrounds on hard cuts separates two kinds of content (claim vs product) and creates a pulse without any transition effect.
- **Evidence:** L08, 4 cuts, every one flipping polarity [O/M]; L11, polarity flips on whips [O]; 05 flips from paper to near-black inside a morph [O]; 17 flips to a pale end card [O].
- **Fails when:** They come faster than three a second (P-071). An earlier note said "more than one a second is tiring". That was a guess, and 01 and 08 contradict it: they flip about once a second for the whole film and stay readable, because the subject does not move (P-055).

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
  - 05: one object is every scene [O]; 17: a card folds and becomes the next card [O]; 21: a tick becomes rings [O]; 22: a date dot fills with a photo and grows into it [O]; 33: a card from the stack becomes the scene [O]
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

## P-018 Cause → effect: an action triggers the transition — *established*
- **Claim:** When an on-screen action (click, tap, hover) causes the scene change, the edit feels inevitable rather than arbitrary.
- **Evidence:** L04 send click → bloom → bubble [O]; L01 click "Review deposit" → flip → success [O]; IG06 hover → "shades" → colour cards [O]; 05, 17 and 18, where a pressed button turns into what follows [O].
- **Apply:** Put the transition origin exactly at the action point. Add a short anticipation (a press, scale-down or wind-up rotation) before the effect.

## P-019 A morphing container keeps the anchor while content changes — *repeated*
- **Claim:** A container (pill, card) that resizes to fit new content lets the eye stay put while information swaps.
- **Evidence:** L04 "Someone's [label]": the pill width animates per word with a slot-roll inside [O]; 05: one rounded shape goes from date to card to button to call bar to photo, 12 changes in 11 s [M]; 18: a selection box stretches to fit its words [O].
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

## P-041 Keep one protagonist object on screen — *established*
- **Evidence:** IG11 the phone, the whole film [O]; L04 the chat UI atoms throughout [O]; L01 the product card [O]; 05 the pill, in every frame [O]; 20 a number that stays in the centre while dozens of shots change behind it [O].

## P-042 Demonstrate a principle by animating one parameter — *single*
- **Evidence:** IG02 corner radius ↑ turns a threatening robot face into a friendly one [O].
- **Apply:** For "before / after" or "why X works", keep everything fixed and animate one variable on screen.

## P-043 Shape language pre-sets how motion is read — *single (+ design canon)*
- **Claim:** Round shapes read safe and friendly; square or sharp shapes with red read as a threat. A bounce on a sharp red object reads as aggressive; the same bounce on a round, soft object reads as playful.
- **Evidence:** IG02's thesis + demo [O]. Consistent with L04 (round bubbles, friendly) and L09 (round button) [O].

## P-044 Genre grammar must match the size of the claim — *single (negative example)*
- **Claim:** Cinematic trailer grammar (letterbox, dolly, volumetric light, space) signals historic importance. On a small product it reads as inflated, and on a vague claim it hides the lack of substance.
- **Evidence:** IG05 [O]. Contrast: L11 (a 13 s, honest, fast UI piece).

---

*P-045 to P-052 come from the prompts behind 234 films made with Claude and shown on prompt-motion.com, read on 23 October 2026. [P] means a maker says they work this way. It is a method, not a measurement. Nothing was copied.*

## P-045 A brief decides; a short prompt gambles — *established [P]*
- **Claim:** One 26-word prompt run 33+ times gave results from 0 to 17,000 likes. The 21 long prompts share six parts: inputs (with defaults), direction (one concept + look + banned list), structure (tempo, bars, beat map), build method, gotchas, and a review gate before the full render.
- **Apply:** Write those six parts before animating anything (`workflows/direct-a-brief.md` step 0).

## P-046 A banned list with replacements — *established [P]* (12 creators)
- **Claim:** The recurring giveaways of undesigned motion: glows, particle bursts, crossfades/blur-ins, bouncy easing everywhere, text and frames in the corners, holds over 1 s, UI gradients, stock UI kits, unseeded randomness, "anything that looks like a template".
- **Apply:** Name the replacement next to each ban ("no crossfades: every scene grows out of the last"). Overlaps P-012 and the strip test.

## P-047 The protagonist never teleports — *repeated [P]* (3 creators) + P-041
- **Claim:** When one object carries the film (a ball, a dot, a shape), every hand-off shows its path, or it is fully covered when it changes place.
- **Apply:** Travel on a visible arc, or hide the jump under a full-frame flood (P-048).

## P-048 The flood: farthest corner, about 0.3 s, top layer — *repeated [P]*
- **Claim:** A colour flood from an object reads as a transition only if it reaches the farthest corner (radius = distance to the farthest corner, plus a margin) in about 0.3 to 0.35 s and sits above every layer. Faster or partial reads as a flash.
- **Apply:** Swap the scene under full cover (P-004), then shrink the flood into the next scene's object.

## P-049 Plan on a beat grid — *established as a method [P], not confirmed in finished films [M]*
- **Claim:** A tempo and a number of bars replace the word "dynamic": scenes change on bar lines, small events land on beats. 14 of 21 long prompts work this way.
- **What films really do:** in 30 references only 31% of 418 cuts fall within 35 ms of a sound hit. Chance gives 29% (P-066). So the grid is a good way to **plan and count**, not something viewers will miss.
- **Fails when:** Every beat has the same event and nothing grows. Leave one bar of breath before the resolution (P-014).
- **Apply:** `beats(120)` in the kit. With a voiceover, the words lead (P-025).

## P-050 Frame = pure function of time — *established [P]*
- **Claim:** Every style computed from time (no transitions, timers or carried state); springs in closed form; a value with many targets is a sum of one spring per change. Renders become reproducible and any frame can be checked alone.

## P-051 The review gate — *established [P]* (10 creators)
- **Claim:** Before the full render: one still per beat, looked at; fix anything off the grid, cramped or unreadable. After: scan the final file for single-frame pops (a frame changing 3× more than its neighbours) and inspect frames decoded from the MP4.
- **Apply:** `render.mjs --at` makes the sheet, `doctor.py` finds single-frame faults, `eyes.py strip` shows them.

## P-052 Text swaps get their own timing — *repeated [P]*
- **Claim:** Outgoing text must be gone before incoming text takes the same space; text swapping inside a morphing container needs its own enter and exit, or it overlaps.

---

*P-053 to P-074 come from the second set of references (measured in December 2026) and from review rounds on finished films.*

## P-053 One continuous take — *established [M]*
- **Claim:** The films that feel most expensive hardly cut. The scene keeps changing instead of being replaced.
- **Evidence:** 20 of 31 films spend at least half their time in shots of 5 s or longer. Twelve interface and type films average under one cut in ten seconds; 05 and 18 have none [M].
- **Why:** Nobody has to find their place again, so attention stays on the idea.
- **Fails when:** A person is talking (P-068), or the scenes really have nothing in common. Then cut.
- **Apply:** Choose one carrier (object, line, surface, camera path) and write the film as a list of what it becomes.

## P-054 Leave most of the frame alone — *established [M]*
- **Claim:** In strong designed films about four fifths of the picture does not move at any moment.
- **Evidence:** Quiet part of the frame: 86% in calm interface films, 83% in brand films, at least 70% in 20 of 31. Founder films are the exception with 17% [M].
- **Apply:** Before adding movement, ask what will stand still so that it can be seen.

## P-055 Change the world, nail the subject — *repeated [M][O]*
- **Claim:** Ground and colours may jump on a single frame if the subject keeps its place, size and pose.
- **Evidence:** 01 changes ground and interface colour every 5 frames for a stretch, and 01 and 08 flip 12 and 17 times in about 17 s. The phone does not move by a pixel [M]. L08, L11 (P-010) [O].
- **Fails when:** The subject shifts, or the flips pass the safety limit (P-071).

## P-056 Focus as the only glue — *repeated [O]*
- **Claim:** A film can use one soft device, out of focus and back, for every join. It reads as calm and expensive.
- **Evidence:** 24 and 33; 05 blurs every change of content [O].
- **Fails when:** The film needs energy. A blur never surprises.

## P-057 A hold still breathes — *single [M]*
- **Claim:** In a continuous film nothing ever stops completely. A hold keeps a trace of the last movement.
- **Evidence:** 05: holds last 10 to 30 frames and drift by 1 to 3% the whole time [M].
- **Fails when:** The thing is text people must read, a chart, an amount or the final logo. Those stand still.

## P-058 The pointer changes what it touches — *single [O]*
- **Evidence:** 22: a red dot moves across dates, and the digits under it invert, one after another [O].
- **Apply:** Let selection show itself in the thing selected (colour, weight, light), not only in a ring around it.

## P-059 Put graphics in the room — *repeated [O]*
- **Claim:** Type and interface that live inside a real place are believed faster and remembered longer than the same thing laid over footage.
- **Evidence:** 04, notifications above a real phone; 16, the film plays on a monitor in a dim room; 25, words on a keyboard, on walls and in someone's glasses [O].
- **Apply:** `camera.md`, part 8.

## P-060 Jump in size to keep time — *repeated [O]*
- **Claim:** A word fills the frame and then sits small. The size change is the beat.
- **Evidence:** 16, about 3 frames; 21, a button becomes one huge word in a single frame [O].
- **Fails when:** Both sizes are similar, or it happens in every sentence.

## P-061 Press, collapse, become — *repeated [M][O]*
- **Claim:** The most satisfying interface moment: the thing pressed gathers itself and turns into its own result.
- **Evidence:** 17: glow gathers, the button shrinks and turns into a tilted card, about 10 frames [M]. 05: a card collapses into a button in 7 frames and overshoots by about 30%, with a 3-frame dip before each big change [M].
- **Apply:** `kit/moves/become.html`. Leave the overshoot out when money is involved (P-039).

## P-062 New things push old things — *single [M]*
- **Evidence:** 04: each new notification shoves the stack up, about 8 frames [M].
- **Apply:** Let arrivals have consequences. It also shows quantity without a number.

## P-063 One treatment makes strangers a family — *single [O]*
- **Claim:** Very different pictures can be joined by giving them the same treatment first, and only then moving or merging them.
- **Evidence:** 33: photos turn into the same two-colour gradient and then melt together [O]. IG09 does it with grey and one orange (P-023) [O].

## P-064 The shadow can do the moving — *single [O]*
- **Evidence:** 08: flat pills throw long shadows that travel. It gives depth without any 3D [O].

## P-065 A strict palette and one lit phrase — *repeated [O]*
- **Claim:** The sentence is all there, dim. One phrase is lit. The eye reads the whole and keeps the part.
- **Evidence:** 19: blue, off-white and near-black only, one phrase bright. 33: the newest word is lit and cools down [O].
- **Fails when:** The dim part is too pale to read, or more than one phrase is lit.

## P-066 Sync is a choice — *measured, negative result [M]*
- **Claim:** In finished films cuts are not on the beat more often than chance. Exact sync is a tool for a few moments, not a rule for all of them.
- **Evidence:** 418 cuts in 30 films: 31% within 35 ms of a hit, 29% expected by chance. For moves 29% and 30%. Only 01 and 08 are clearly locked [M].
- **Caution:** "Hits" are peaks found by a program, with voices included. Nobody has checked by ear.
- **Apply:** Lock two to five moments exactly. Never be a little early (`sound.md`).

## P-067 Arrive early, land softly, stop — *repeated [M]*
- **Evidence:** The busiest third is the last one in only 7 of 31 films, and the last third is the calmest in 17. But 10, 12, 22 and 33 then stay 3.6 to 4.4 s on almost nothing [M].
- **Apply:** Peak at 60 to 75%. Hold the last picture 1.5 to 3 s. Out.

## P-068 Founder films: one voice, a picture a second — *repeated [M] (two makers)*
- **Evidence:** 26, 27, 29, 30 and 31: middle shot 1.1 s, 93% of the time in motion, only 17% of the frame quiet [M]. In the solo films the shots on the face are much longer, up to 16 s, and the cuts come in bursts when something is named [O].
- **Fails when:** The voice stops. Then the speed looks nervous.
- **Apply:** `people.md`.

## P-069 A flip needs one frame where nothing can be seen — *repeated [M][O]*
- **Evidence:** 11: a fold takes 0.8 s, one half after the other, and each half shows its new skin from exactly its edge-on frame [M]. L01: about 100 ms out and 270 ms in [O]. Supports P-004 and P-005.

## P-070 Turn it to face you before it has to be read — *repeated [O]*
- **Evidence:** 17: cards come in tilted and blurred, and settle flat. 33: a card leaves the stack and turns to the viewer in about half a second [M].
- **Apply:** Tilt says "this is an object". Flat says "read this".

## P-071 Never more than three flashes a second — *a limit, not a style (WCAG 2.3.1)*
- **Evidence:** 01, 02, 16, 20, 23 and 27 break it in places [M]. 28 looks like a fast strobe but changes about every 6 frames and stays inside.
- **Apply:** `doctor.py` checks it. `safety.md` explains it.

## P-072 One device for each kind of idea — *single [O]*
- **Claim:** An explainer becomes easy to follow when each kind of statement always gets the same kind of picture.
- **Evidence:** 33: a big number becomes a cloud in space, a list becomes a pan, a pain becomes an error, a step becomes a tap, an ability becomes one word over a card [O].
- **Apply:** Write the table before you storyboard. Four or five kinds are enough.

## P-073 One cheap signature trick — *single (one maker) [O]*
- **Claim:** One small device, used with confidence, makes simple footage look designed.
- **Evidence:** 28 tints whole shots in one colour after another. 29 leaves the opening title standing while the shots change underneath, and once cuts seven times in 1.8 s [O].

## P-074 Show newcomers the way in — *learned in review [R]*
- **Claim:** For people who have never opened the product, a beautiful film without the real screens and the real path fails, even if they love it.
- **Evidence:** A finished film was praised and still sent back: the viewer could not tell what to press. Half a minute of real screens with a ring where to tap solved it.
- **Apply:** `product.md`, parts 1 and 5.

---

## Traps while building (each cost someone a render) [P][tested]
- `will-change` on anything the camera scales blurs its text.
- Opacity or filter on a `preserve-3d` element flattens it and shows both faces: fade a wrapper, or choose the visible face from the rotation angle.
- Transparent fades show what's behind: fade into the background colour first.
- A 0.05 s fade reads as a pop; a highlight box behind a word reads as a text selection.
- A camera that resets to 1.0 during a hand-off snaps; never zoom in then out back to back; interpolate zoom in log space.
- Motion blur from too few moments shows copies: 4 is visible, 8 often, 16 rarely. Things that cross the frame in under 0.2 s need 24 to 44 [tested].
- Chromium can misread `backdrop-filter: url()` displacement maps; cloning the scene behind the glass avoids it.

## Cross-corpus anti-patterns (seen, measured, avoid)
- **Dead air at the end:** L02 (≈8 s black), IG01 (≈7 s), IG05 (≈4 s). Always trim and check the last frame.
- **"AI" visual clichés:** a glowing isometric chip, neon rims on tilted glass panels, robot-and-human hands reaching (IG05, IG08), glitch faces, data starfields (L02, IG05).
- **Low-contrast captions** on pale gradients (L05).
- **Repeating one beat pattern 10+ times** without escalation (L12).
- **Shock imagery as a joke** (IG01 "Wasted" overlay; IG04).
- Averaging moments across a hard cut makes a ghost of both scenes. Cut exactly on a frame, or only where the picture is fully covered [tested].
- Text measured before its font has loaded gets another font's widths [tested].
- Clearing or removing a covered element while its cover still moves makes it pop [tested].
- A computer that falls asleep during a render can cut the connection to the browser. The kit now keeps the computer awake and carries on if the browser is lost [tested].
