# The kit: from an idea to a finished film

A film is one HTML page with a function that paints any moment. `render.mjs` turns the page into a real video with true motion blur and, if you list the sounds, with sound.

Needs Node 22 or newer, Python 3, ffmpeg and a Chromium browser (Chrome, Edge, Brave). Nothing to install with npm. Nothing is uploaded.

**Contents:** 1 the path · 2 the page · 3 painting · 4 movement · 5 charts and maps · 6 sound · 7 rendering · 8 traps · 9 other tools

## 1. The path

`KIT` stands for this folder.

```bash
cp KIT/template.html film.html                                   # or one of KIT/moves/*.html
node KIT/render.mjs film.html sheet.jpg --at 0,0.8,1.6,2.4,4     # look first. One still for each beat
node KIT/render.mjs film.html draft.mp4 --draft                  # rough, quick, with sound
node KIT/render.mjs film.html film.mp4                           # finished, with sound
python3 -I ../scripts/doctor.py film.mp4                         # faults a preview hides
```

`node KIT/render.mjs film.html` alone opens a preview: Space plays with sound, arrows step one frame (with Shift ten), B turns on motion blur, G shows the safe area.

**Look at the sheet before you render, and at strips of every join after** (`eyes.py strip`). Most faults are visible in stills, and stills take seconds.

## 2. The page

```html
<!doctype html><html lang="en"><meta charset="utf-8"><title>My film</title>
<style>@font-face { font-family: "Mine"; src: url("mine.woff2"); font-weight: 100 900; }</style>
<script type="module">
import { film, type, box, dot } from "/kit/stage.js";
import { ease, during, spring } from "/kit/motion.js";

const T = { word: 0, press: 1.2, end: 4 };          // the score: every time in one place
let title;

film({
  width: 1920, height: 1080, fps: 60, seconds: T.end, ground: "#F4F2EE",
  cues: [{ at: T.press, file: "tap-*" }],
  load() { title = type("Everything moves", { size: 220, weight: 700, family: "Mine" }); },
  draw(s, t) { s.paint((c) => title.draw(c, 960 - title.w / 2, 600, { color: "#111" })); },
});
</script></html>
```

| Option | Means |
|---|---|
| `width, height, fps, seconds` | 1920 × 1080, 60 a second, unless you say otherwise. Tall: 1080 × 1920 |
| `ground` | a colour, a function of time, or `null` for a clear ground (`.mov`, `.webp`) |
| `samples` | moments in each frame, for motion blur. 16 is fine; up to 44 for very fast moves |
| `shutter` | 0.5 is a film camera. Higher smears more |
| `grain` | 0.01 to 0.02 hides steps in soft gradients |
| `load(s)` | runs once: measure words, fetch pictures and data |
| `cues` | the sound list, or a function that returns it after `load` |
| `draw(s, t)` | paints time `t` from nothing |

**The one rule:** `draw` must not remember anything. Same `t`, same picture. No `Math.random()` (use `hash`), no `Date`, no counters. Otherwise motion blur and jumping to a time stop working.

Keep every time in one object, `T`. Moving a beat is then one change, and picture and sound move together.

## 3. Painting

Later things lie on top. Coordinates are film pixels.

| Call | For |
|---|---|
| `s.paint((c) => …)` | anything a canvas can draw: shapes, pictures, words. `c.now` is the time of the whole frame: use it for digits |
| `type(text, {size, weight, family, tracking, tabular})` | a line of words. `.w` width, `.cap` height of a capital, `.draw(c, x, y, {color, alpha, each})`. x is the left end, y the baseline |
| `each: (g) => ({dx, dy, alpha, scale, rot, blur, color})` | moves letters one by one. `g.word`, `g.i`, `g.x`, `g.w` say which letter it is |
| `box(c, x, y, w, h, r)`, `dot(c, x, y, r)` | paths: then set `c.fillStyle` and call `c.fill()` |
| `s.card(name, w, h, paint, key)` then `s.put(name, {x, y, z, rx, ry, rz, scale, alpha, blur, shadow})` | a flat picture placed in space: tilted screens, stacks, flips. Repainted only when `key` changes |
| `s.relief(name, photo, {w, dome, rough})`, then `s.put(name, {lamp: {from, height, dark, power}})` | a cut-out photo you can light from any side: `from` 0 is right, 90 below, 180 left, 270 above, `height` 5 grazes the surface, 90 is noon. Call `relief` in `load` |
| `s.camera({x, y, z, rx, ry, rz, lens, focus, aperture})` | moves the camera and chooses what is sharp. Call it before what it should see |
| `s.project(x, y, z)` | where a point in space lands on the picture |
| `s.blobs([{x, y, r}, {x, y, w, h, r}], {color, melt})` | shapes that melt into each other |
| `s.glass({x, y, w, h, r})` | bends what is already painted behind it |
| `s.dots([{x, y, z, r, color}])` | up to 200,000 dots in space, each with its own focus |

Space: z = 0 is the picture, positive z comes towards you, y goes down.

Load pictures in `load`: `photo = await createImageBitmap(await (await fetch("media/hands.jpg")).blob());` then `c.drawImage(photo, …)`.

## 4. Movement

Everything is a number that depends on `t`.

| Call | Gives |
|---|---|
| `during(t, start, length, curve)` | 0 to 1 while it happens |
| `ease.enter` `ease.exit` `ease.camera` `ease.handoff` | arriving, leaving, cameras, into the next scene |
| `ease.slide` `ease.cruise`, `travel(a, b)` | like a train: speeds up, keeps going, brakes and truly stops. For numbers and anything that must stop with its sound |
| `spring(t - start, {duration, bounce})` | 0 to 1 with weight. `bounce: 0` for money and serious things |
| `track([[time, value, options], …])` | a value with many stops, always smooth, even when interrupted. One for x, one for y |
| `edges(keys, size)` | stretches while it travels, like a drop |
| `drop(t, {height, fall, keep})` | falls, lands, bounces. `.up`, `.force` (how hard it hit), `.since` |
| `squash(k)`, `arc(a, b, k, lift)`, `after(f, delay)` | flattening, curved paths, things that follow |
| `stagger(i, n, {step, from, most})` | the order in a group, never longer than `most` |
| `zoom(a, b, k)` | sizes for a zoom that feels even |
| `speak(text, {start})`, `readTime(text)`, `beats(bpm, first)` | the time of each word, how long to hold, where the beat is |
| `cover(x, y, w, h)` | the radius a circle needs to fill the frame |
| `hash(i)`, `wander(t, seed)` | chance that repeats exactly, calm drifting |
| `mixColor(a, b, k)`, `contrast(a, b)`, `count(v)` | colours between, readability, 1,234 |

## 5. Charts and maps

```js
import { look, number, bars, line, hundred, slope, areas, map } from "/kit/charts.js";
const L = look("#101014", "#FF5A1F", "Mine");            // ground, the one accent, typeface
const c1 = bars({ box: [200, 260, 1300, 560], data: [["Lagos", 41], ["Accra", 22]], hot: "Lagos", unit: "%", start: 1, look: L });
film({ cues: [...c1.cues], draw(s, t) { s.paint((c) => c1.draw(c, t)); } });
```

| Chart | One sentence it can say |
|---|---|
| `number` | "It is this much." |
| `bars` | "This one is larger than those." |
| `line` | "It has been growing." With `top: "open"` the scale opens as it grows |
| `hundred` | "18 of 100 of us." `shape: "person"` or `"dot"` |
| `slope` | "Before and after." |
| `areas` | "This is many times that." The area is the value |
| `map` | "It is here." Needs a file from `scout.py map`, or `world.json` in this folder |

Each has `draw(c, t)`, `spot(name, t)` (where a thing is, for the camera or the next scene), `cues` (a quiet sound when something stops), `lands` and `done`.

They keep you honest: bars start at zero, nothing passes its value, number, shape and sound stop on the same frame, a scale change is shown. `hot` turns to the accent only after the others have arrived. Build your own chart when the story needs it, and keep those rules (`knowledge/data.md`). See `moves/scale.html` and `moves/hundred.html`.

## 6. Sound

`cues` is a list of `{ at, file, gain, pan, pitch, length }`. **`at` is the moment you hear it:** the tool finds the hit inside the file and puts it there.

- `file` can be a name from `sounds/sounds.json`, such as `"land-soft-1"`, or your own file next to the page. **A star takes the variants in turn:** `"tap-*"`.
- `"hit": "end"` makes a riser stop on the moment. `"hit": 0.12` sets the point by hand.
- With music or a voice, give an object: `cues: { effects: […], music: { file: "song.mp3", from: 12, gain: -8 }, voice: [{ file: "voice.wav", at: 0.4 }] }`. The music steps back under the voice by itself.
- **Silence needs a floor.** `cues: { room: -50, effects: […] }` puts the faint air of an empty room under the film, so that a pause sounds chosen and not broken. (Not in the preview.)
- The result is brought to −14 LUFS (loudness as ears feel it) with safe peaks.

`node KIT/render.mjs film.html cues.json` writes the list for `mix.py`, if you want to work on the mix alone. Finished sound from elsewhere: `--audio mix.wav`. None: `--silent`.

The 47 sounds in `sounds/` are free for any use, no credit needed (CC0). `scout.py sounds` and `scout.py music` find more, `ears.py` describes them, `knowledge/vibes.md` says which feeling needs what.

## 7. Rendering

| Want | Command ending |
|---|---|
| Film for anywhere | `film.mp4` |
| Clear ground, for editing programs | `film.mov` with `ground: null` |
| Moving picture for a web page or README | `film.webp --width 800 --fps 25` |
| Old e-mail programs | `film.gif --width 600 --fps 12 --colors 64` |
| Single moments | `sheet.jpg --at 0.5,1.2,3` |
| One page that plays anywhere, with sound | `share.html` |
| Only a stretch | `--from 2 --to 4` |
| Best quality for fast moves | `--samples 32` |

A 20 second film at 1080p60 takes a few minutes. If the browser dies or the computer sleeps, rendering carries on where it was.

Pages without `stage.js` work too: set `window.film = { width, height, fps, seconds, seek(t) }` and let `seek` paint time `t`, with any HTML or SVG. That is slower, because every moment is a screenshot.

## 8. Traps

- **A hard cut inside a frame makes a ghost,** because a frame is an average of moments. Decide which scene is on with `c.now` or `s.now`, not with `t`.
- **Digits smear** if they follow `t`. Use `c.now`.
- **Words measured before the font has loaded** are the wrong width. Measure inside `load`.
- **Zoom from a measured point,** not from a guess. At ×90, 27 pixels of error put the target outside the picture.
- **The preview has no motion blur** until you press B, and it hides faults that last one frame. Look at strips of the real file.
- **A thing covered by another thing stays painted** until the cover is complete.
- **Very large blurred cards are slow.** Blur a smaller card and scale it up.
- **The first frame is your cover picture.** Do not leave it empty.

## 9. Other tools

The knowledge does not depend on this kit. `knowledge/timing.md` has the curves for CSS, Framer Motion, GSAP, Remotion, After Effects and DaVinci Resolve. In React projects, `motion.js` can be imported as it is: it is plain functions.
