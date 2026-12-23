# Vibes: which feeling needs which sound, light and speed

A feeling is not one choice. Tempo, sound material, room, colour and movement all have to say the same thing, or one of them has to disagree on purpose. Tags as in `taste.md`.

**Contents:** 1 start with the feeling · 2 the table · 3 one sound world · 4 what an event sounds like · 5 music and the story · 6 against the picture · 7 checks

## 1. Start with the feeling

Write one word for the first second and one for the last. **The film is the way between them.** "Worried → relieved" already tells you the light, the tempo and where the music changes. One word for the whole film ("inspiring") tells you nothing.

## 2. The table

Tempo and energy come from 92 pieces of music that their composer had labelled himself [M, one composer]. The rest is craft [C]. `ears.py --for "warm hopeful"` compares any track with the same numbers.

| Feeling | Beats a minute | Energy | Sounds like | Effects made of | Room | Moves | Light and colour |
|---|---|---|---|---|---|---|---|
| **Calm, peaceful** | 50 to 90 | very low | one piano, soft pads, long notes, much air | felt, cloth, breath | large and soft | slow, no bounce, long holds | low contrast, one soft side light |
| **Warm, hopeful** | 60 to 120 | low, growing | guitar, piano, real strings, hand claps late | wood, paper, a cup put down | a small room | settles gently, things arrive in pairs | late sun, cream and one strong warm colour |
| **Happy, playful** | 95 to 140 | high | plucked strings, marimba, whistle, claps | pops, knocks, rubber | dry and close | bounce, overshoot, squash | bright flat colours |
| **Premium, elegant** | 60 to 110 | low | few notes, deep soft bass, one bright detail | glass, metal, leather, a lens | large but quiet | long arrivals, no bounce, one thing at a time | near-black or near-white, one edge of light |
| **Confident, modern** | 85 to 125 | medium high | tight drums, warm bass, short chords | clicks, soft thuds, air | dry | fast starts, exact stops | strong contrast, one accent |
| **Tech, precise** | 95 to 128 | medium high | pulses, short synthetic notes, no melody needed | switches, ticks, small glass | dry, then suddenly wide | straight lines, equal steps | cool neutrals, thin light |
| **Driving, energetic** | 110 to 170 | very high | drums first, bass, little harmony | whooshes, hits, crowd | dry | short shots, hand-overs at full speed | full colour flips |
| **Epic, proud** | 70 to 150 | grows | low drums, brass or choir, wide strings | stone, large doors, wind | very large | slow and huge, then one sudden move | dark to light |
| **Tense, urgent** | 60 to 165 | uneven | one note that stays, a pulse, scratchy strings | ticking, breath, metal | close, then nothing | stops too early, camera creeps | hard side light, much black |
| **Curious, mysterious** | 55 to 125 | medium | plucked notes with gaps, odd intervals | keys, paper, drops | large, with echo | uncovers slowly, looks around corners | small pools of light |
| **Sad, honest** | 45 to 100 | very low | solo piano or cello, or no music | room tone, footsteps, a clock | a real room | almost still | grey daylight |
| **Nostalgic, dreamy** | 55 to 100 | low | tape piano, music box, soft choir | projector, vinyl, wind | far away | drifts, dissolves are allowed here | faded, warm shadows, soft edges |

Search words for music: put **two** feelings and one instrument (`music "warm hopeful" --with piano`). One word gives you the average of everything.

## 3. One sound world

**Choose one material for all effects, the way you choose one typeface.** A film where everything is wood sounds made by one hand. A film with a whoosh from one library, a pop from another and a game sound for success sounds like a toy box.

| World | For | Kit sounds to begin with |
|---|---|---|
| **Fingers and glass** | apps, phones, precise tools | `tap-*`, `glass`, `chime`, `switch-on`, `tick-*` |
| **Wood and paper** | shops, food, schools, craft, public services | `knock`, `page-*`, `land-soft-*`, `cloth` |
| **Metal and lock** | money, safety, cars, tools | `latch`, `metal`, `coins`, `land-heavy` |
| **Air and weight** | launches, big type, brand films | `whoosh*`, `sweep`, `land-heavy`, `land-logo` |
| **Desk** | software, writing, code | `key-*`, `press`, `release`, `tick-*` |
| **Stone and bell** | institutions, history, ceremonies | `land-stone`, `door`, `bell` |

Two worlds at most: one for small things, one for the big moment. Put all of them in the same room: if the music has echo, the effects need a little too.

## 4. What an event sounds like

Ask three questions: **what is it made of, how big is it, how near is it?** Not "what does an app sound like".

| On screen | First choice in the kit | Level | Note |
|---|---|---|---|
| Finger presses | `tap-*` | −6 to −10 | on the frame of contact |
| Mouse: down, up | `press`, `release` | −8 | two sounds, about 0.1 s apart |
| Small thing appears, pushed by something | `pop-1` | −8 | none if nothing caused it |
| Card lands | `land-soft-*` | −4 | new variant each time |
| Big word, big number stops | `land-heavy` | −2 | silence for 0.1 to 0.3 s before it |
| Fast move, page thrown | `flick-*`, `whoosh` | −8 | loudest where it is fastest |
| Camera flies, scene grows | `whoosh-deep`, `sweep` | −8 | starts before you see it |
| Number counts | `tick-*`, getting slower | −14 | the last one is different |
| Before the turn | `rise-short`, `rise-long` with `"hit": "end"` | −10 | cut it off dead at the turn |
| Payment, saved, sent | `success`, `coins` | −6 | once. Never while it is still pending |
| Not possible | `refuse` | −8 | short and low, never a buzzer |
| Lock, safe | `latch` | −6 | |
| Logo | `land-logo`, or two notes of the music | −3 | let it ring, do not cut the tail |

Levels are starting points against music at about −8. Under a voice, 4 to 6 lower.

## 5. Music and the story

- **Choose the piece by its shape first, by its style second.** You need a quiet start, one lift, and an end. `ears.py` draws the shape: `▂▂▃▅▇█▆▃`.
- Put the lift on the turn of the film: 60 to 70% of the way. The tool suggests the part that does this.
- **The gap:** stop the music for half a beat before the turn. It costs nothing and always works.
- No music for the first second is a hook too. A single real sound in silence makes people look up.
- The last note belongs to the logo. If the piece does not end, end it yourself: cut on a downbeat and leave the tail of `land-logo`.
- **Local ears.** Music that means "celebration" in one country means "advert" or "funeral" in another. For a local audience ask someone from there, and use instruments from there only if someone who knows them agrees.

## 6. Against the picture

When everything says the same thing, nobody listens. One element may disagree: calm music over a storm, a children's piano over bare numbers, silence over a crowd. It works **once**, and only when the viewer can feel the reason. If you have to explain it, go back to the table.

## 7. Checks

- Take the picture away: do you still feel the change from the first word to the last?
- Take the music away: do the effects alone tell what happens?
- On a phone, at half volume: which hits are gone? (`doctor.py` measures it.)
- Is any sound there only because it was silent? Take it out.
- Did a person listen? A program can say "82 beats a minute, bright, lifts at 0:19". It cannot say "I like it". Say so when you hand it over.
