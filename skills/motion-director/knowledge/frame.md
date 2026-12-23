# The frame: composition, colour, light, material, finish

Freeze any moment of a good film and you have a good picture. Tags as in `taste.md`.

**Contents:** 1 compose for movement · 2 light and dark before colour · 3 colour · 4 light and shadow · 5 material · 6 finish

## 1. Compose for movement

- **One place to look.** Size, contrast, movement, a face, or empty space around it: the eye goes to whatever has most of these. If two things have the same amount, the viewer chooses, and half of them choose wrong.
- **Compose the first and the last frame of every move, then animate between them.** A move that ends in an accidental composition looks unfinished, however smooth it was.
- **Leave room in front.** Things that travel or look somewhere need space on that side, until they arrive.
- **Crop with courage.** A thing cut off by the edge feels larger than the screen. A thing that fits neatly inside feels small.
- **Change size by a lot.** 1 to 1.5 looks like a mistake. 1 to 6 looks like a decision.
- **Three depths** when the scene is a place: something near and soft, the subject sharp, something far. (`camera.md`)
- **Silhouette test.** Fill the subject with black. Can you still tell what it is and what it is doing? Turn it until you can. Show actions from the side, with the point of contact in view.
- **Centre is fine** when there is one thing to say. Otherwise use the emptiness: the weight on one side, the room on the other.
- Margins of 5% all round in 16:9. A tall video has its own (`formats.md`).
- **In a tall frame** stack things, and move up and down. Do not shrink a wide layout into it.

## 2. Light and dark before colour

Sketch each scene with three greys. If it works in grey it will work in colour. If it does not, no colour will save it.

- **The subject gets the strongest contrast in the frame.** Everything else stays closer together.
- **The murky middle** is the most common reason a frame looks amateur: dark blue on dark purple with a soft glow, everything between 20 and 45% bright. [R] Move the ground clearly up or down.
- Light, dark and middle grounds are used equally often: 9, 9 and 13 of 31 references. [M] There is no "right" ground. There is a wrong one: the one that does not decide.
- **Lay the scenes side by side as small pictures.** They should differ in brightness as well as in content. That row is the film's rhythm for the eye.

## 3. Colour

- **Two neutrals and one accent.** 60 / 30 / 10 is a fair start [C]. Often the accent does better at 1% until its moment comes, and then takes everything.
- **Take it from the thing itself:** the product, the packaging, the street, the uniform. "Tech blue" belongs to nobody.
- **Write a colour script:** one row of swatches, one per scene, before you build. Where does the accent grow? Where does it leave?
- **Warm against cool** does more than five different hues.
- For large areas avoid pure black and pure white. Around `#0B0B0C` to `#161618` and `#F3F1EC` to `#FAFAF8` leave room for shadow and light. [C]
- **Mix colours the way eyes do.** A plain mix of blue and yellow passes through grey. `mixColor()` does not.
- **Contrast:** 4.5 to 1 for text, 3 to 1 for very large text. `contrast()` tells you.
- **Never by colour alone.** About one man in twelve confuses red and green. Add shape, position or a word.
- **Colours have owners.** Parties, clubs, religions, rivals. Ask before you paint a whole frame in one.
- **As an event:** the ground flips on the frame while the subject stays nailed (`transitions.md`), and never faster than `safety.md` allows.

## 4. Light and shadow

- **One main light for the whole film, from one side.** Every shadow agrees with it. Two suns look like a collage, even to people who cannot say why.
- **A shadow tells height.** Small, dark and close: touching. Large, soft and far: floating. When a thing lands, its shadow must meet it at the same moment.
- **The shadow can be the motion.** In ref 08, flat pills throw long moving shadows, and nothing else needs to be 3D. [O]
- **Hard light** is graphic and energetic. **Soft light** from a large source is calm and expensive.
- **Shiny things show what is around them.** Give them large soft rectangles to reflect, not points. One slow reflection travelling along an edge does more than ten sparkles.
- **Separate subject and ground** with a rim of light, a paler area behind, or blur. Not with an outline.
- **Light can act:** a lamp goes on, a door opens, a cloud passes. Give it a cause.
- A gradient on a flat shape needs a reason too. If no light explains it, use one flat colour.

## 5. Material

Pick one, and let it decide how things move.

| Made of | It moves like | It is good for |
|---|---|---|
| **Paper** | Flips, folds, slides, casts thin shadows, never stretches | Editorial, education, politics, history |
| **Glass** | Bends what is behind it, slides without friction, catches light on the rim | Choosing, magnifying, layers |
| **Metal** | Heavy: slow to start, stops dead, rings | Precision, tools, value |
| **Rubber, clay** | Squashes, stretches, springs back | Play, children, food |
| **Ink, print** | Appears where pressure is, bleeds, misregisters | Culture, music, local shops |
| **Screen light** | Cuts, blinks, scrolls, has no weight at all | Software |
| **Liquid** | Joins and splits. `s.blobs()` | Merging, flow, transformation |
| **Real things filmed** | As they are | Trust |

- **Glass** only works with something behind it. It needs four things: bending near the edge, a thin bright rim that agrees with the light, slight blur inside, and content passing underneath (`glass.html`).
- **Grain** at 2 to 4% ties drawn and filmed parts together and stops gradients showing steps. More than that is a style, so choose it as one.
- **Photos and drawings in one film** need the same light direction, the same grain and the same black level.
- If an effect is prettier than the product, the effect is in the wrong film.

## 6. Finish

Look at each scene at full size and at phone size. This list is what separates a professional frame from a good attempt.

- [ ] Fast things have motion blur, and you cannot count the copies.
- [ ] Gradients have no steps. `doctor.py` measures this; 19 of 33 references fail it on dark or soft areas. [M]
- [ ] Words do not tremble while they move slowly.
- [ ] Corners agree: the inner radius is the outer radius minus the gap between them.
- [ ] Lines are one weight throughout, and never under 2 px at 1080p.
- [ ] Round things and pointed things are centred by eye, not by number. A play triangle sits a little to the right.
- [ ] Numbers do not jump in width while they count.
- [ ] Real apostrophes and quotation marks: ’ “ ”.
- [ ] Screens inside the film are sharp enough for the closest moment, at twice the pixels you think.
- [ ] No default icons. Draw three good ones or use none.
- [ ] Nothing touches the edge by accident.
- [ ] The very first and the very last frame are both good pictures.
