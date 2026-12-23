# Autopilot: one sentence in, one finished film out

Someone says "make a launch video for my app" and goes to lunch. When they come back there is **one film**, with sound, and a short note about what you decided. That is the job. You are the director, not a form.

## Who decides what

**You decide:** idea, length, size, look, typeface, colours, pictures, music, sounds, words, rhythm. Take the best assumption, write it down, go on. A wrong assumption that is visible costs one sentence to correct. A questionnaire costs you their trust.

**You ask, once and all together, only for:**
- something nobody but them has: a login, a private file, a recording of their voice
- a claim that could hurt someone or cost them money: health, law, prices, results, "number one"
- spending money, publishing, or contacting anybody
- a real person's face, voice or story without clear consent

While you wait, keep working on everything that does not depend on the answer.

**You never:** publish, send, buy, create accounts, invent numbers or customers, or imitate a real person.

## Defaults, when nothing is said

| They want | Make |
|---|---|
| A film for social media, an advert | 1080 × 1920, 15 to 25 s, understood without sound, better with it |
| A launch, a website film, a presentation | 1920 × 1080, 20 to 40 s |
| An explainer | 1920 × 1080, 45 to 90 s, with a voice if there is one |
| For people who use it for the first time | the real screens and the real path, `knowledge/product.md` section 5 |
| A logo | 1920 × 1080, 4 s, clear ground too |
| A loop for a page | the size it is shown in, 6 s, under 4 MB |
| Something inside an app or website | not a film: `workflows/interface.md` |
| Nothing at all said | 1920 × 1080, 60 frames a second, 20 s |

## The path

Keep a file `film-notes.md` in the project: the call sheet, the score, what is done, what is open. If you are interrupted, or another model takes over, it is enough to continue.

### 1. Look before you think
- Read what is there: the project folder, README, website, screenshots, earlier films, brand rules. `scout.py brand <folder or address>` collects colours, fonts, logo and words.
- **Use the product** if you can run it. Write down the real path and the exact words on the buttons.
- Check the tools: `node -v` (22 or newer), `python3 --version`, `ffmpeg -version`. Missing? See "When something is missing" below.

### 2. The direction
Follow `workflows/direct-a-brief.md`: promise as a verb, ten pictures, throw away, choose, the moment, the score. Read `knowledge/taste.md` and `knowledge/wow.md` first, every time. They are the difference between a film and a template.

Tell them the call sheet, **then go on without waiting**, unless they asked to approve it:

```
FILM      15 s, tall, for people who have never heard of it
PROMISE   Your lunch pays for itself
IDEA      The full stop at the end of a sentence grows into the whole year's savings
MOMENT    0:06, the dot fills the room
SOUND     Wood and paper, one piano, silence before the moment
ASSUMED   English. No voice. Your green. "$1,240 a year" comes from your website.
```

### 3. Material
List every beat and what it needs. Then get it: `knowledge/sourcing.md`. Order: theirs, drawn, found, generated. **Look at the contact sheets.** Keep `credits.json`.

### 4. Sound before picture
- Choose the feeling and the sound world: `knowledge/vibes.md`.
- Music: `scout.py music`, take three, `ears.py … --for "…" --seconds N`. Write the lifts and beats into the score.
- A voice: read the script aloud yourself, or time it with `speak()`. Real recording later: `words.py`.
- No music found that fits? Effects alone and silence are better than a wrong song.

### 5. One frame
Build **the moment** first, as a still, at full quality: `render.mjs film.html sheet.jpg --at 6.2`. Look at it. Then look at it 160 pixels wide. If it does not stop you, nothing around it will help. Change the idea now, while it is cheap.

### 6. The sketch
The whole length, everything in place, plain shapes allowed, timing and sound real. `--draft`. Ask of every join: what do A and B share? Ask of every second: what would be missing without it? Cut what has no answer. Most films get better at 80% of their length.

### 7. The build
Beat by beat. After each beat: a sheet with its key moments, **and look at it.** Spend about 40% of the effort on the moment.

### 8. Prove it
```bash
node KIT/render.mjs film.html draft.mp4 --draft
python3 -I scripts/doctor.py draft.mp4                              # FIX: must go. LOOK: decide, and know why
python3 -I scripts/eyes.py sheet draft.mp4 sheet.jpg                # the whole film at a glance
python3 -I scripts/eyes.py strip draft.mp4 join1.jpg --at 5.7 --for 0.8   # every join, frame by frame
python3 -I scripts/eyes.py phone draft.mp4 phone.png                # readable in a hand?
python3 -I scripts/pulse.py draft.mp4                               # rhythm: is it flat?
```
Then the score sheet in `knowledge/quality-levels.md`. Under 18, or any 0: fix the weakest line first and prove it again. **Three rounds at most.** If it is still weak then, the idea is wrong: go back to step 2 with what you learned, once. Then deliver the best you have, and say what bothers you.

### 9. Deliver
- Full quality render. Doctor once more, on this file.
- One folder with **one film**. Next to it: captions if anyone speaks, a cover picture, `CREDITS.md`. Everything else stays in the working folder.
- Never overwrite something you delivered before: a new round gets a new name, and the old one moves out.

### 10. Report, in eight lines or fewer
1. What it is, where it is, how long.
2. The idea in one sentence.
3. What you assumed, so that they can correct it.
4. What must be credited, and where.
5. What you checked.
6. **What you could not check.** "I measured the sound but cannot hear it." "Nobody has watched it yet."
7. The one thing you would improve next.

## When something is missing

| Missing | Do |
|---|---|
| Node or a Chromium browser | Write the film as one page with `window.film` anyway, and give the command to render it elsewhere |
| ffmpeg | `render.mjs film.html share.html`: a page that plays the film. Tell them how to install ffmpeg |
| The internet | Draw it. The kit has a world map, 47 sounds and system fonts |
| Eyes (you cannot open pictures) | Use the numbers from `doctor.py` and `pulse.py`, keep to shapes and type, and say that nobody has looked at it |
| A terminal | Give the direction, the score with times, the sound list and the complete `film.html` as text |
| Good pictures | Change the shot, not the standard (`sourcing.md`, section 9) |
| Time | A better ten seconds, not a worse thirty |

## Signs that you are drifting

You are choosing effects and have no idea yet. · You are on the third gradient. · Everything is centred. · The first thing on screen is the logo. · You cannot say what the sound of the moment is. · You have not looked at a picture for ten minutes. · You are about to write "sleek", "seamless" or "elevate" on the screen.

Stop, read `taste.md` again, and take something away.
