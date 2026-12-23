# Type in motion

Words on screen are pictures that people also read. Tags as in `taste.md`.

## 1. Fewer, larger

- **Nothing under 3% of the frame height** (32 px at 1080p). Working sizes are 8 to 20%. The one word that matters: 40 to 100%, cropped if you like.
- 7 words in a frame. 12 in a line people hear at the same time.
- **Reading time:** 0.4 s to notice, then 15 characters a second, counted from when the words are still. `readTime()`.
- No eyebrow labels, no numbering, no "fig. 1", no corner notes. If it matters, make it big. If it does not, delete it. [R]
- Sentence case. Capitals only for one short word that shouts.

## 2. The face

- **One family, two or three weights.** Size does the work: jump 4 to 10 times, not 1.5.
- Choose it by the brand's voice, not by fashion. Say the first line aloud in that voice, then look at the letters: round, narrow, blunt, precise?
- Large type wants tighter spacing: -2 to -5% of the size above 100 px, and lines 0.95 to 1.1 apart.
- Check the characters you need: ₦ £ €, accents, ɓ ɗ ƙ and other local letters, a real apostrophe ’.
- **Rights:** desktop, web, app and video use can be separate licences. Open licences (SIL OFL) are safe for all; keep the licence file with the font.

## 3. Ways for words to arrive

Pick **one** for the film, and one exception.

| Way | Feels like | How |
|---|---|---|
| At the speed of speech | Someone is telling you | Words in clusters, breaths at the commas. `speak()`, or real word times |
| From behind an edge | Precise, printed | A mask at the baseline, 0.3 to 0.45 s, no fade |
| Out of focus | Calm, waking up | Blur 10 px to 0 in 0.35 s, with a small rise |
| Pushed in | Physical | The new line shoves the old one up |
| Typed | A person is doing this | Uneven timing, pauses before hard words, and a reason to type |
| Grown from a pressed point | Cause and effect | From the finger, not from the centre |
| Cut in | Blunt | On the beat, full size, no easing |

- **By word** for sentences, **by line** for paragraphs, **by letter** only for one short word.
- They leave in a third of the time, together, one way.
- Keep the newest word near the same place, so the eye rests. Never make a word people have already read jump to a new line.

## 4. Things type can do

- **Change size to keep time.** A word fills the frame, then the same phrase lands small. [O: 16, 21] The jump takes about 3 frames.
- **Light one phrase.** The whole sentence sits there, dim; one part is lit, then the next. [O: 19, 33] The newest word is bright and cools down.
- **Do what it says.** "Stretch" stretches, "fall" falls. Once or twice a film (P-017).
- **Be a place.** Something bounces on the letters, walks through a gap between them, hides behind one. [O: 16]
- **Be a window.** Footage inside the letters. Needs a heavy weight and a short word.
- **Swap one slot.** "Be a ___": the frame of the sentence stays, one word rolls. The slot's width moves with it (P-019).
- **Change weight, not size,** to move emphasis along a line. Variable fonts do this smoothly.
- **Sit in the room.** On the wall, on the screen, reflected in glasses, half hidden by a shoulder. [O: 16, 25]
- **Count.** Digits of one width (tabular), last value exact, then hold.

## 5. What breaks

- Text measured before the font has loaded gets another font's widths: letters overlap or drift. Load fonts first, then lay out. [tested]
- Live text in a browser trembles when it moves slowly or scales. Lay it out large and move it as a picture. [tested]
- Tracking that animates on more than one word looks like a mistake.
- Overshoot above 3% makes words nervous.
- Descenders (g, p, y) cut off by a mask. Look at the frame.
- Text over footage: darken, blur or empty the area behind it. An outline or a drop shadow is a patch, not a solution.
- Joined scripts such as Arabic must move by word or by line; by letter they fall apart. German and Finnish run about a third longer than English. Leave room.

## 6. Captions

Captions are for people who cannot hear, or whose sound is off. They are not a design element that repeats the headline.

- Two lines at most, about 42 characters a line in 16:9, and about half of that in a tall video.
- On screen at least 5/6 of a second; up to 20 characters a second for adults, slower for children.
- Break lines where the sentence breathes. Change on the shot change when you can.
- Say who speaks when it is not obvious, and name sounds that matter.
- Keep them clear of the platform's buttons (`formats.md`), and of your own large type. When the design already shows the spoken words in full, that scene needs no caption.
- Ship a caption file (`.srt`) with the film as well, so that players and search engines can use it.
