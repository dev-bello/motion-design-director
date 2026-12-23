# Transitions: how one scene becomes the next

A transition is not something you add between scenes. It is what the two scenes have in common. So design it from the pair, never from a list of effects. Tags as in `taste.md`.

## 1. Ask what A and B share

| If B is… | Then | Example |
|---|---|---|
| **inside** A | Go through: zoom into the hole, window, letter, screen | `through.html` |
| **caused by** A | Press, and the thing pressed becomes the result | `become.html` |
| **the same kind of thing** | Match cut: same shape, same place, new world | `match.html` |
| **the whole that A belongs to** | Pull back | `pullback.html` |
| **the opposite** of A | Hard cut with the ground flipped, light to dark (P-010) | |
| **next to** A | One camera carries you there: pan, crane, walk | |
| **later** | Same frame, changed light, or one thing that ages | |
| **the answer** | Something in A moves aside and B was behind it all along (P-009) | |
| **made of** A | The pieces regroup: dots, tiles, letters | `people.html` |
| **a new thought** | Cut. On a clause, or on the beat. Clean and unashamed | |

If nothing fits, cut. A plain cut is a transition. A preset wipe is an apology.

**Use two kinds per film,** and break the pattern once.

## 2. The three questions

For every join, write down:
1. **Bridge:** what is on screen in both scenes? A shape, a colour, a direction, an object, a sound.
2. **Swap:** at which frame does the picture change, and why can nobody see it? Edge-on, fastest blur, covered, full-frame colour (P-004).
3. **Cause:** what on screen makes it happen? (P-018)

## 3. How to do them well

**Match cut.** Same position, size and direction to the pixel. Two or three worlds are a coincidence, five are a statement. Cut every 0.4 to 0.7 s, and let one of them last longer.

**Go through.** The next scene is visible in the opening from the start. Zoom by the same factor every moment (`zoom()`), aim with a measured point rather than a guess, and leave at full speed. A 27 px aiming error at 90 times size sends you off the screen. [tested]

**Flood.** A colour grows from an object to the farthest corner in 0.3 to 0.35 s, on top of everything (P-048). The object must have that colour already. `cover()` gives the radius.

**Become.** Width, height, corner radius and colour travel together on one clock. The contents do not morph: old words leave in 0.12 s while the box moves fast, new words arrive after. **Old and new words never share a place** (P-052). We broke this rule in our own demo, and only the frame strip showed it.

**Pass in front.** Put the old message in the path of the new subject. Do not remove the message while the cover is moving; let it be covered. [tested]

**Whip.** 5 to 9 frames of directional blur, with the swap at the fastest frame. The new scene arrives moving in the same direction and settles.

**Focus.** Blur out, swap, sharpen. 0.4 to 0.6 s in all. Two references use it as the only glue between scenes. [O: 24, 33] It is calm; it does not carry excitement.

**Fold or flip.** Each half swaps at the edge-on frame. Fast out, slower in, corners lifting a little. In ref 11 the whole fold takes 0.8 s: the left half goes first, the right half follows 8 frames later, and the moving half is slightly blurred. [M]

**Colour flip.** The ground changes on the frame, the subject does not move by a pixel. Ref 01 does it every 5 frames for a second or so. [M] Keep it under the flash limit (`safety.md`).

**Sound first.** Let the next scene's sound start 0.2 to 0.5 s before its picture, or let this scene's sound run on over the next. The most invisible transition there is. [C]

## 4. Where the eye is

At the join, the viewer looks at one point. Put B's subject there, or give them something to follow from A's point to B's. If the eye has to search, the transition failed, however smooth it was. In doubt, mark the subject's position in the last frame of A and the first frame of B and compare.

## 5. Patterns that work together

1. **Cause, cover, result.** A press → fast exit into a covered moment → the result settles → hold.
2. **Bridge.** A shape in A with B's colour → a short hold → it grows at rising speed → B's first element lands on the very frame the field is full.
3. **Claim, proof.** A sentence in the product's path → the product covers it → the next sentence uses the space this frees.
4. **Three and turn.** Three short beats with the same treatment → the third carries the word that matters → the rhythm changes.
5. **One metaphor per claim** (voiceover). A clause → a physical picture → one keyword set in the scene → the change on the first syllable.
6. **Process.** A step → a verb → an object that does the verb → a number shows the scale. One object stays through all of it.
7. **Trust.** The world dims → the decision stays sharp, with the amount → no bounce → hold a second or more → an explicit press → a result that is built, not flashed. Use this for every payment, permission and signature.

Patterns are explanations, not templates. Change at least two ingredients.

## 6. Check every join

`eyes.py strip film.mp4 out.jpg --at <join - 0.3> --for 0.8` and look for:
- the swap frame: hidden, or does it pop?
- anything that vanishes while still visible
- old and new text on top of each other
- a ghost frame with both scenes in it
- a flat, empty stretch where the zoom has finished and nothing has begun
- where the eye lands in the first frame of B
