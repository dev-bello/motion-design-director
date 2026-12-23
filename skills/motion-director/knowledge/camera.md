# Camera: moving, looking, focusing

A camera is the viewer's body. Move it only when they would move. Tags as in `taste.md`.

**Contents:** 1 the words · 2 the rules · 3 lenses · 4 focus · 5 depth without 3D · 6 tilted screens · 7 when real 3D is worth it · 8 graphics in real footage

## 1. What each move says

| Move | It says | Watch out |
|---|---|---|
| **Locked** | Watch this. Something will happen inside the frame | Needs a strong composition |
| **Push in** | This matters. Someone is thinking | Slow, or it becomes a threat |
| **Pull back** | There is more. Or: alone | Each stop must be a complete picture |
| **Pan, tilt** (turning in place) | Look over there | Someone or something should ask for it |
| **Slide, rise** (moving sideways, up) | We are passing by. Layers separate | Needs near and far things |
| **Orbit** | It has other sides. It is real | Under 40° unless the back is interesting |
| **Follow** | We are with them | Stay a little late, never ahead |
| **Whip** | Meanwhile! | Hides a cut in 5 to 9 frames |
| **Snap zoom** | Ha. Or: look! | Once |
| **Macro** | Feel the surface | Real texture or none |
| **From above** | Order, plan, a table, a map | Flat light looks dead: keep shadows |
| **Handheld** | Someone is really here | Slow and small: 0.3 to 0.6% of the frame. `wander()` |
| **Roll** | Something is wrong. Or pure energy | Come back level |
| **Focus pull** | Not that. This | The cheapest and most elegant move there is |

## 2. Rules

1. **One move at a time.** Two at most, blended. A push plus an orbit plus a tilt is a screensaver.
2. **Start and stop on composed frames.** In between, any frame is allowed to be messy.
3. **Follow the action,** 0.05 to 0.15 s late, and settle a little after it does (P-006). A camera that knows the future feels fake.
4. **Never quite still.** In long takes a hold keeps 1 to 3% of slow movement. [M: ref 05] It is the difference between a film and a screenshot.
5. **Zoom by multiplying.** Going from 1 to 100 in equal steps rushes at the small end and crawls at the large one. `zoom()` keeps the feeling of speed even.
6. **Keep one direction** for "forward" through the whole film. If the hero travels right in scene 1, they do not travel left in scene 2, unless they turn back.
7. **At 24 or 30 frames a second, pan slowly.** Something that must stay readable should take several seconds to cross the frame, or it stutters. [C] At 60 with motion blur you are freer.
8. **No flying through nothing.** Speed is only visible against things that pass close by.
9. A move across a cut keeps its direction and speed: end moving, start moving.

## 3. Lenses

A lens decides how big near things look next to far things. In the kit, `lens` is the height of the view as an angle.

| Kit `lens` | Like a camera lens of | Feels |
|---|---|---|
| 53 | 24 mm | Inside it. Fast, exaggerated, a bit heroic |
| 38 | 35 mm | Standing there |
| 27 | 50 mm | Natural |
| 16 | 85 mm | Portrait. Calm, flat, expensive |
| 10 | 135 mm | Far away and compressed |

- Tilted screens and cards look best between 16 and 35. Wider bends the text.
- Do not change lens inside a scene unless the change is the idea.

## 4. Focus

- Focus is a pointer. Blur what is not being talked about, keep sharp what people need (`focus.html`).
- A pull takes 0.4 to 0.7 s, eased at both ends, and lands exactly when the voice or the finger does.
- A soft shape in the foreground gives depth to a flat scene at no cost.
- Real blur is round, and bright points in it become discs. Blurring a picture in an editor does neither. `s.camera({ aperture, focus })` does both.
- Never blur an amount, a name or a button that someone is about to decide on.

## 5. Depth without 3D

Five things tell the eye how far something is. Two are usually enough:
1. **Overlap:** something is in front.
2. **Speed:** near things move more than far ones. Half the distance, twice the speed.
3. **Size.**
4. **Shadow:** its softness and offset.
5. **Air:** far things are paler, bluer, softer.

Flat cards placed in space (`s.put`) with a moving camera give all five.

## 6. Tilted screens

- Lay the screen back 8 to 35° and turn it 10 to 30° to show that it is an object. **Straighten it before anyone has to read or decide.**
- The part you mean lifts off the page towards the viewer, with its own shadow, and the rest falls out of focus. [O: 04, 33] Or the whole card comes in tilted and blurred, and settles flat before it has to be read. [O: 17]
- From a stack, bring one card forward and turn it to face the viewer, about 0.5 s. [M: ref 33]
- Land it before anything else moves. A card still arriving while its phone already leaves looks broken. [R]

## 7. When real 3D is worth it

Use a 3D program when the object's own form is the point, when the camera goes round it, or when glass, metal, cloth or liquid must behave. Otherwise it costs days and takes away control.

What we learned the hard way: [R]
- Render a small, fast version of the whole move first. Fix timing there, not at full quality.
- Things that must jump from one place to another need stepped keys. Smooth keys send them flying across the picture for one frame.
- Clear glass throws a dark shadow by default. Turn its shadow off or make it light.
- Render in pieces of 60 to 100 frames, so that one crash costs minutes.
- Keep words out of the 3D render. Put them on top afterwards; words always change.
- Look at every tenth frame of the finished render. Preview pictures hide single-frame faults.

## 8. Graphics in real footage

Three of the strongest references put their graphics inside a room instead of on top of it: notifications floating over a real phone (04), a whole film playing on a real monitor at dusk (16), words on a keyboard and posters along a wall (25). [O]

- **Something real must pass in front of it.** A shoulder, a hand, a door frame. Nothing sells a graphic faster. [C]
- It takes the room's light: same direction, same black level, a little of the wall's colour, the same grain and blur.
- It touches things: sits on the table, hangs on the wall, is reflected in the window or in someone's glasses. [O: 25]
- Track real corners, by hand if needed. A drift of 2 px is visible.
- Shoot for it: keep one clear surface, move the camera slowly, and leave two seconds at each end.
