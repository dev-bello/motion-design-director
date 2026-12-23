# Sound: half of the film

People forgive a soft picture. They leave when the sound is bad. Tags as in `taste.md`.

**Contents:** 1 start here · 2 five jobs · 3 how exact is in time · 4 effects · 5 voice · 6 music · 7 the mix · 8 check

## 1. Start here

Choose music and voice **before** the moving sketch, not after the edit. Then the picture has something to answer to, and most timing decisions are already made.

Order: words → scratch voice (your own, on a phone) → temporary music → moving sketch → final voice → final music → effects → mix.

No sound in the brief? Say so, and plan one of three honest versions: music only, effects only, or silent with captions. Each is a different film.

## 2. Five jobs

| | Its job | The usual mistake |
|---|---|---|
| **Voice** | Meaning, trust | Too fast, too glossy, reads the screen aloud |
| **Effects** | Contact, weight, cause | A whoosh on everything |
| **Music** | Pace, feeling, how far along we are | Picked last, never changes |
| **Room** | A place exists | Missing, so scenes feel cut out |
| **Silence** | Now | Never used |

## 3. How exact is "in time"?

- **People notice sound that is early sooner than sound that is late:** from about 45 ms early, but only from about 125 ms late (ITU-R BT.1359-1). In life sound always arrives after light. So if you must miss, miss late, by a frame or two.
- **Contact sounds sit on the frame of contact,** not on the start of the move.
- **A whoosh is loudest where the thing is fastest,** not where it starts.
- **Sync is a choice, not a law.** In 30 references, 31% of cuts fall on a sound hit within 35 ms. Pure chance would give 29%. Only two are truly locked, and those two share one template. [M] Lock the moments that carry the idea and let the rest breathe. Then the locked ones are felt.
- `pulse.py` lists the hits in any track. `beats()` gives you the grid. `pulse.py` also compares the cuts with the hits, always next to what chance would give. `words.py --cuts` does the same for a voice.

## 4. Effects

Every visible **contact** has a sound. Not every movement.

| What happens | It sounds like |
|---|---|
| Press | Short, dry, close. A second, higher click on release |
| Slide, fly past | Air. Rises and falls with the speed |
| Land | A low body plus a small click on top, so that phones can play it |
| Appear without a cause | Nothing. (And why does it appear without a cause?) |
| Count up | Ticks that get slower. The last one is different |
| Open, unfold | Soft, rising, with some room |
| Success | Two notes at most. Warm, not a slot machine |
| Refuse, error | Short and low. Never a buzzer |
| Paper, glass, cloth | The real thing, recorded near |

- **Size is pitch.** Large things are low and slow. Small things are high and short.
- **Two or three layers:** the click (when), the body (how heavy), the tail (where are we).
- **Never the same recording twice in a row.** Change pitch by a few percent and level by a decibel or two, or it sounds like a machine gun.
- **Distance:** farther is quieter, duller and has more room.
- One room for all of them. Put effects that ring in the key of the music.
- **Take the sound away 0.1 to 0.4 s before the big moment.** That gap is louder than the hit.
- An effect nobody notices, but everybody misses when it is off, is the right level.

## 5. Voice

- **Cast the person who would really say this.** Age, accent and warmth matter more than polish. For a local audience, a local voice.
- **Direct with a situation, not an adjective.** "You're telling your sister in the kitchen" works. "More energetic" does not.
- 2.3 to 2.7 words a second. **Never speed a recording up, never cut inside a word or a breath.** Reviewers hear it at once. [R] If it is too long, cut words from the script.
- No silence longer than about 0.3 s inside a sentence, unless it means something. [R] Leave the breaths: they make it human.
- Ask someone who speaks the language about names, places and numbers before you record.
- Record close (a hand's width and a half), in a room with soft things in it. Three takes, plus one that is "too much". It is often the best.
- **Animate to the real words.** `words.py` gives the time of each one.
- **Synthetic voice:** fine for drafts, and for finals if the client agrees and it sounds like a person. Take the calm reading, not the "advert" one. Say that it is synthetic wherever people could be misled. Never make a voice that imitates a real person without their written consent.

## 6. Music

- **Brief it like a scene:** what it must do, length, speed, instruments, three examples with the second you mean, where it drops out, how it ends.
- **It must change.** Something leaves or arrives every 8 bars. A loop is wallpaper.
- Under a voice: no singing, and few notes in the middle of the range where speech lives.
- Cut the picture to its structure, or edit the music to the picture. An edit in music goes on a downbeat with a short crossfade.
- **End it.** A final chord or a stop. A fade-out says "we ran out".
- **Licence:** check commercial use, paid advertising, every platform, every country, how long, and whether edits are allowed. "Royalty-free" does not mean free, and it does not mean licensed. Songs offered inside social apps are often not cleared for business accounts. Keep the licence file with the project.
- Use music made or licensed by people for client work, unless the client asks for something else. Synthesised filler was rejected every time we tried it. [R]

## 7. The mix

| | Target |
|---|---|
| Voice above everything else | at least 12 dB [R] |
| Music under voice | 6 to 10 dB lower than when it plays alone, moving over 0.2 to 0.4 s |
| Whole film, online | about −14 LUFS |
| Loudest peak | −1 dB true peak, better −1.5, because compression adds a little |
| Every clip | 5 to 20 ms fade at both ends, or it clicks |

(LUFS is loudness the way ears feel it, over the whole film. True peak is the highest point the speaker will really reach.) Television uses other targets: ask the station.

In the kit you write the sounds next to the picture, as `cues`, and rendering mixes them to these targets (`kit/GUIDE.md`, section 6). `kit/mix.py` does it alone and tells you the margin it measured. The 47 sounds in `kit/sounds/` are free for any use. To find more and to judge what you cannot hear: `sourcing.md`. Which feeling needs which sound: `vibes.md`.

Listen on a phone speaker (everything below about 150 Hz is gone), on headphones (clicks, breaths) and once very quietly (is every word still there?).

## 8. Check

- [ ] Works with the sound off.
- [ ] Works with the picture off.
- [ ] The big moment has silence before it.
- [ ] Nothing is early.
- [ ] No sound without a cause, no contact without a sound.
- [ ] The voice says nothing the text already says.
- [ ] Licence and consent are in the folder.
- [ ] A person has listened. A tool measures level. It cannot tell you whether it is good.
