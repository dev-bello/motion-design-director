# Judge a film, then make it better

Works for your own render and for somebody else's film. **Judge the file, not the code and not your memory.** You need its pictures in front of you.

## 1. Collect

```bash
python3 -I scripts/doctor.py film.mp4                     # faults
python3 -I scripts/pulse.py film.mp4 --out look           # rhythm, on one picture
python3 -I scripts/eyes.py sheet film.mp4 look/sheet.jpg  # the whole film
python3 -I scripts/eyes.py phone film.mp4 look/phone.png  # in a hand
python3 -I scripts/eyes.py strip film.mp4 look/join1.jpg --at 5.7 --for 0.8     # one for every join and for the moment
```

Open all of them. Then watch, if you can. If you cannot watch or hear, say so in the first line of your answer.

## 2. Say what it is

One sentence: "The one where …". If you cannot finish it, that is the first finding, and probably the most important.

Then the score sheet from `knowledge/quality-levels.md`, with a reason and a time for every point.

## 3. Go through it in this order

Large things first. There is no point in correcting a curve in a scene that should not exist.

| | Ask | Typical fix |
|---|---|---|
| **Idea** | Take away blur, glow, grain, particles. What is left? | a new idea for one scene, not an effect |
| **Order** | Does it begin with a question and end on the answer? | swap scenes, cut the introduction |
| **The moment** | Is there one? Is it quiet before and still after? | take away sound and movement 0.2 s before, hold 0.8 s after |
| **Clear** | One thing at a time? Readable on the phone picture? | larger, fewer, later |
| **Joins** | On the strip: does anything pop, vanish, overlap, stall? | hand over at rising speed, leave covered things in place |
| **Rhythm** | In the pulse picture: is it a flat carpet? | one place faster, one place still |
| **Curves** | One curve for each kind of move? Does something creep at the end? | `timing.md` |
| **Look** | Squint. One grey? More than one accent? | light against dark, take colours away |
| **Sound** | Which hits have no cause? Which causes have no sound? Gone on a phone? | fewer sounds, one world |
| **Finish** | Everything the doctor said | fix every FIX, answer every LOOK |
| **Truth** | Every number, button, person, claim | source, or out |

**Zoom targets:** measure the centre from a frame. **Covered things:** never remove them early. **Digits:** change between frames. These three were our own most common mistakes.

## 4. Write it so that somebody can do it

> `0:07.4` The card needs 0.6 s to leave and competes with the new headline. → Let it leave in 0.2 s, speeding up, and start the headline 0.1 s after it.

Time, what is wrong, why it matters, exactly what to change. "Make it smoother" is not a note.

- At most **five** notes in a round, the most important first. Somebody who gets thirty does the easy ones.
- Say what is good and must stay. People repair things that were not broken.
- Personal taste is marked as taste.

## 5. After the changes

- The whole film again, not only the changed place.
- Compare: `eyes.py pair old.mp4 new.mp4 pair.jpg`.
- Score it again. If the sum did not rise, the change was only a change.

**Somebody else's comments** ("make it pop"): `knowledge/clients.md` section 5 says what they usually mean.
