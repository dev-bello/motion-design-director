# Formats, export, delivery

Tags as in `taste.md`. Platform numbers change: check the platform's own page when a campaign depends on one.

**Contents:** 1 where it will be seen · 2 safe areas · 3 from wide to tall · 4 loops · 5 export · 6 steps in gradients · 7 delivery

## 1. Where it will be seen

| Place | Size | Frames | Length | Think about |
|---|---|---|---|---|
| YouTube, website, presentation | 1920 × 1080 or 3840 × 2160 | 30 or 60 | as needed | First frame and thumbnail |
| Reels, TikTok, Shorts | 1080 × 1920 | 30 or 60 | 6 to 45 s | Buttons cover the edges. Often silent at first |
| Feed post | 1080 × 1350 (4:5) | 30 | 6 to 30 s | It is seen small |
| Square | 1080 × 1080 | 30 | 6 to 30 s | |
| Loop at the top of a web page | as shown, at 1× or 2× | 30 | 5 to 12 s | 2 to 4 MB, muted, no words that matter, a still for people who switch motion off |
| App store preview | the store's exact sizes | 30 | up to about 30 s | Only real screens. Read the store's rules |
| Television | 1920 × 1080 | 25 or 50 in Africa and Europe, 29.97 or 59.94 in North America | exact to the frame | Ask the station for its sheet: loudness, safe areas, flash test |
| Stage, shop, LED wall | the wall's real pixels | 50 or 60 | loop | Distance, brightness, no thin lines. Test on the wall |
| Interface (Lottie, Rive) | vector | 60 | under 1 s, or a loop | No blur, few layers |
| E-mail | GIF, 600 px wide | 10 to 15 | 2 to 5 s | Under 1 MB, and the first frame says everything, because some programs show only that |

Ask where it runs **before** the first sketch. A film composed for a wall fails on a phone.

## 2. Safe areas in tall video

The apps put names, captions and buttons over your picture. These are approximate, measured by third parties, for 1080 × 1920:

| | Top | Bottom | Right |
|---|---|---|---|
| Shorts | 200 | 420 | 48 |
| Reels | 210 | 440 | 56 |
| TikTok | 210 | 460 | 56 |

Keep words, faces and buttons inside the middle **900 × 1400**. Let the picture itself run to the edges. The kit's preview shows the area when you press G.

In wide video keep 5% free on each side.

## 3. From wide to tall

It is a new composition, not a crop.
- One thing at a time, stacked instead of side by side.
- Type larger, fewer words in a line.
- Horizontal moves become vertical moves.
- People from the waist up.
- Plan both from the start: keep positions in one table per format, and let the timing be shared.

Make extra sizes only when somebody will use them.

## 4. Loops

- The last frame leads into the first: same positions **and** same speed. Compare them.
- Put the call to action in the middle (P-020).
- Hide the seam in a moment of fast movement or full colour.
- Movement that never repeats exactly (`wander()`) must be faded back to its start.
- Sound needs its own loop, with the tail of the last note laid over the beginning.

## 5. Export

**Keep** a master: ProRes 422 HQ, or ProRes 4444 if the ground is transparent (`.mov` in the kit).
**Deliver** an MP4:

| | |
|---|---|
| Picture | H.264, `yuv420p`, constant quality 14 to 18 (`--quality`), or 16 to 24 Mb/s for 1080p60 |
| Colour | BT.709, and **labelled as such**. Without the label some players show it paler or darker. The kit writes it |
| Start | `+faststart`, so it plays before it has loaded |
| Sound | AAC 256 kb/s or more, 48 kHz, about −14 LUFS, peak below −1 dB |

- Platforms compress again. Give them more quality than they need, never an already small file.
- Transparent video on the web: VP9 `.webm` for Chrome and Firefox, HEVC with alpha for Safari. Always give a still as a fallback.
- Moving WebP is far smaller than GIF and looks better. GIF has 256 colours: flat colours only.

## 6. Steps in gradients

Soft gradients, dark scenes and glows show bands after compression, because 8 bits have too few steps. Nineteen of 33 references have this fault. [M]

- Add a little noise (1 to 2%). The kit does.
- Raise the quality. In our test a dark gradient showed steps at 19 and none at 17. [tested]
- Do not make a gradient longer than its colour difference can carry.
- A general quality score will not notice. `doctor.py` measures steps directly.

## 7. Delivery

1. `python3 -I scripts/doctor.py final.mp4`: nothing marked FIX.
2. Watch it once, full size, with sound, without stopping.
3. Watch it once on a phone, in a bright place, at arm's length.
4. **One final file in the delivery folder.** Captions and the cover picture may sit beside it. Drafts, silent versions and old exports go somewhere else. A folder with five films makes people ask which one is real. [R]
5. A name that says what it is: `brand-subject-16x9-en.mp4`. Not `final_v3_NEW`.
6. Keep with the project: the source, the exact command, font and music licences, consent forms, the source of every number.
7. If an expiry date exists (an election, an offer, a price), write it in the notes.
