# What was tested, and what was not

Three kinds of proof stand behind this library: **known answers** (a tool measures a file whose truth we built ourselves), **render tests** (one variable changed, everything else the same), and **review rounds** with real people [R]. Nothing here says that a film is good. It says that the tools do not lie and that the mechanics hold.

## 1. Known answers

In the repository, folder `tests/`. Each runs in under a minute, offline.

| Run | Checks, among others |
|---|---|
| `python3 tests/test_tools.py` | `pulse.py` finds every cut and invents none, tells real sync from luck, sees early and late peaks. `doctor.py` finds a single wrong frame, a repeated frame, steps in gradients, flashing, dead air, wrong loudness, and stays quiet on a healthy film |
| `python3 tests/test_sound.py` | tempo, key, lifts, endings and hits of built songs. The mix: levels, ducking, peaks, and that every hit lands on its moment. All kit sounds are clean and where the list says |
| `python3 tests/test_scout.py` | licences are read correctly and unknown ones refused, private addresses are refused, scripts in SVG files are refused, credits are complete, values and borders are exact. `--live` asks the real sources |
| `python3 tests/test_cutout.py` | the outline of known shapes, clean edges, nothing overwritten |
| `node --test tests/motion.test.mjs` | springs, gravity, areas, spacing, readability |
| `node --test tests/kit.test.mjs` | colours come out exactly, blur adds up as light, slow type does not tremble, every format has the right length, a browser that dies costs nothing, charts tell the truth, sound arrives at the right time |

**Accuracy we measured on material the tools had not seen:**
- Tempo right, or exactly half or double: 54 of 70 pieces.
- "More driving than" agrees with the composer's label in 92% of pairs, "brighter than" in 72%.
- Word times from a script alone: typically 46 ms off, 9 of 10 within 181 ms, worst 308 ms. Listening with a speech model is more exact and was **not** tested here.

## 2. Render tests

Early ones were built in Remotion (`examples/remotion-tests/`), later ones with the kit.

| Test | Changed | Result |
|---|---|---|
| **T1 Hand-over** | Zoom into a dot with a rising or a falling speed | Falling speed: 0.37 s of empty colour before the next scene. Rising speed: continuous. P-013 holds |
| **T1, by accident** | The zoom centre was 27 px off | At ×90 the dot left the picture. **Measure the centre from a rendered frame** |
| **T2 Blur hides a swap** | Content changed at peak speed | Neither the old nor the new is readable during the swap. Sharp again after 0.37 s |
| **T3 Cover** | Text removed when "covered" | It popped, twice: letters reach below their box. **Never remove what is being covered, let it lie underneath** |
| **T4 Following a turning logo** | | `track.py` lost it. It follows movement in a straight line only |
| **T5 Averaged moments** | How many moments make one frame | 16 are enough for most moves. Very fast ones show separate copies until about 44. A hard cut inside a frame makes a ghost: switch scenes with the frame's time |
| **T6 Slow type** | Letters drawn by the browser against letters drawn as pictures | The browser snaps letters to pixels, so slow zooms tremble. The kit draws them as pictures |
| **T7 Dark gradients** | mp4 quality 19 and 17, with and without grain | Steps at 19, none at 17 |
| **T8 Counters** | Digits following time inside a frame | They smear into an 8. Digits must change between frames |
| **T9 A curve that creeps** | Expo-out against `ease.slide` on a counter | The usual curve still counts for half a second after the sound says stop |
| **T10 Bass hits** | The same hit on a phone's range | A pure low thud disappears. A quiet wooden click on top brings it back |

## 3. Not tested

- Nobody has judged these renders for feel in a controlled way. The makers of this library looked at frames.
- Colours on real televisions and LED walls.
- The kit on Windows. It was built on a Mac. Linux needs a Chromium browser and should work.
- Whether films made this way sell more. That is your test: change one thing, show it to people.
