# Timing: easing, springs, rhythm, blur

Tags as in `taste.md`. Frames are at 30 a second unless noted; the kit uses seconds.

**Contents:** 1 curves · 2 how strong, how long · 3 springs · 4 the animator's rules for graphics · 5 rhythm · 6 blur and frame rate · 7 values for each tool

## 1. One curve per kind of move, for the whole film (P-001)

| Move | Shape | Why | Kit |
|---|---|---|---|
| **Arriving** | Fast start, long settle (ease-out) | Attention lands at once, the settle lets the eye catch it | `ease.enter` or `spring` |
| **Leaving** | Speeds up, 30 to 50% of the arrival's length, or a cut (P-005) | What leaves does not deserve time | `ease.exit` |
| **Handing over to the next scene** | Still speeding up when the cut comes (P-013) | The next scene does the settling. Slowing down here stalls: tested, about 0.37 s of nothing | `ease.handoff`, `zoom()` |
| **Camera, loops** | Gentle at both ends | A camera has mass | `ease.camera` |
| **Physical things** | Gravity, springs | Weight is what makes them real | `drop`, `spring`, `track` |
| **Numbers, bars, things that slide to a stop** | Quick start, long even braking, a real stop | Curves like the first one creep for half a second at the end. A counter must stop when its sound says so | `ease.slide`, `ease.cruise` |
| **Clocks, belts, slow drift** | Constant | Only machines and time move at one speed | `ease.linear` |

**What the references do [M]:** of 440 measured moves longer than a quarter of a second, 46% are fastest in their first 40%, 27% in the middle, 28% in the last 40%. This is energy of the whole frame, so read it as a mix, not as a rule for any one element.

## 2. How strong, how long

- Measured move lengths: a quarter are under 0.2 s, the middle one is 0.58 s, a quarter are over 1.4 s. [M]
- **Bigger and farther takes longer, but not in proportion.** Twice the distance needs about 1.3 times the time. [C]
- A press goes down in 0.06 to 0.1 s and comes back in 0.2 s. A state change takes 0.2 to 0.35 s. An element travels in 0.4 to 0.7 s. A camera takes 0.8 to 2 s. [C, agrees with the references]

| Character | Arrival curve | Length | Bounce |
|---|---|---|---|
| Snappy, decisive | `0.16, 1, 0.3, 1` | 0.3 to 0.5 s | 0 to 0.1 |
| Calm, premium | `0.33, 1, 0.68, 1` | 0.6 to 1 s | 0 |
| Playful, round | spring | 0.4 to 0.6 s | 0.2 to 0.35 |
| Money, safety, health | `0.33, 1, 0.68, 1` | 0.45 to 0.6 s, then hold ≥ 1 s | **0** |

## 3. Springs

Think of a spring as two choices: `duration`, how long it feels, and `bounce`: 0 none, 0.15 alive, 0.3 playful, 0.5 silly.

- Springs join up. A value that is sent somewhere new halfway keeps its speed. `track()` does this, so moves can overlap without a jerk.
- **Overshoot** of 10 to 30% on small, light things reads as snap. [O: ref 05] On text keep it under 3%, or the words look nervous. On full-frame things use none.
- The front edge arrives before the back edge. `edges()` moves the two ends of a pill, cursor or underline separately, front 0.32 s and back 0.62 s, and it stretches as it travels. This one change makes interface shapes feel physical.

## 4. The animator's rules, for shapes and type

1. **Anticipation:** a small move the other way before the big one, 2 to 4 frames (measured: 3). Skip it for things that are pushed by something else.
2. **Overlap:** the next thing starts when the last one is 60 to 80% done. "Finished, pause, next" is what makes a film feel like slides.
3. **Follow-through:** the parts stop at different times. Loose parts last.
4. **Arcs:** thrown and living things curve. Straight lines are for machines, and for text.
5. **Squash and stretch:** keep the area the same. Stretch only when fast, squash only against something. A dot that is long at the top of its jump looks like an egg. We made that mistake; `squash()` with a speed threshold fixed it.
6. **Weight:** heavy things start late, stop dead and shake the ground. Light things start at once, drift, and settle twice.
7. **Secondary action:** one thing reacts to the main thing: a shadow, a neighbour pushed aside. One.
8. **Spacing:** look at the gaps between frames, not at the clock. `eyes.py trail` shows them.

## 5. Rhythm

- **Holds:** readable text needs 0.4 s plus its length at 15 characters a second, counted from when it stops moving. `readTime()`.
- **Stillness before the hit:** 0.1 to 0.27 s (4 to 8 frames), P-029. Take the sound away too.
- **Stagger:** 0.07 to 0.1 s for words, 0.03 to 0.05 s for small things. The whole group arrives inside 0.6 s, however many there are. `stagger()` squeezes it for you.
- **Beat grid:** at 120 beats a minute a beat is 0.5 s and a bar is 2 s. Scene changes on bars, landings on beats, small things on halves. Leave one bar empty before the end.
- **Is it locked to the sound?** Mostly not, in the references. Across 30 films and 418 cuts, 31% fall within 35 ms of a sound hit, and 29% would by pure chance. Only two are clearly locked, and those two share one template. [M] So sync is a decision, not a law. When you do decide on it, hit it exactly (`sound.md`), because near misses are worse than no sync.
- **Voice leads.** With a voiceover, scenes start on the first syllable of a clause (P-025), or change inside a move.
- **Break the pattern before the payoff** (P-014): long after short, or one stop.

## 6. Blur and frame rate

- **Motion blur is what the eye expects.** Without it fast things look like a row of copies. The kit averages many moments while the shutter is open: at 60 frames a second and half-open shutter that is 8 ms of light.
- **How many moments?** 16 for normal moves, 24 to 44 for something crossing the frame in under 0.2 s. If you can count the copies, use more.
- **A trap we fell into:** averaging across a hard cut mixes both scenes into one ghost frame. Start scenes exactly on frame times, or change the picture only where it is fully covered.
- **Text people should read must be still,** not only slow.
- **60** frames a second for interface, type and fast graphics · **30** for social and mixed work · **24 or 25** for live action and characters · **12** (each drawing held twice) for a handmade look. Choose one per film.
- Slow moves need sub-pixel drawing. Text drawn straight on a canvas or scaled in a browser snaps to whole pixels and trembles; `type()` in the kit draws each letter once and moves it as a picture.

## 7. The same shape in each tool

| Shape | Remotion | CSS, Motion | GSAP | DaVinci Resolve, After Effects |
|---|---|---|---|---|
| Arrive, snappy | `Easing.bezier(0.16,1,0.3,1)` | `cubic-bezier(0.16,1,0.3,1)` | `expo.out` | Steep at the first key, long flat handle into the last |
| Arrive, calm | `Easing.out(Easing.cubic)` | `cubic-bezier(0.33,1,0.68,1)` | `power2.out` | The same, gentler |
| Leave, hand over | `Easing.in(Easing.cubic)` | `cubic-bezier(0.5,0,0.75,0)` | `power2.in` | Flat at the first key, steep into the last |
| Camera | `Easing.inOut(Easing.cubic)` | `cubic-bezier(0.65,0,0.35,1)` | `power2.inOut` | Smooth keys at both ends |
| Spring | `spring({fps, frame, config:{damping:200}})` | `type:"spring", bounce:0, duration:0.5` | `back.out(1.2)` is close, or a custom ease | Bake it, or shape it by hand |
| Even zoom | `from * (to/from) ** ease(t)` | the same | the same, in `onUpdate` | Expression, or exponential scale |

Check that an effect exists in the user's version of the tool before you promise it.

**Never claim another film's exact curve from its whole-frame energy.** Follow one element: `eyes.py curves` draws it, `track.py` measures it.
