# Benchmarks: measured on 31 films

Numbers from `scripts/pulse.py`, run on December 2026's library: references 01 to 33 without 32 (the same file as 05) and with the two three-second clips 11a and 11b left out. Lowest to highest, with the middle one in bold.

**How to use this.** Make a rough cut, run `python3 -I scripts/pulse.py film.mp4`, and compare it with the right column. A number outside the range is not a fault. It is a question: did you mean it?

| | Calm interface and type (12 films) | Brand and showreel (7) | Founder and team (5) | Short product and social (4) | Colour-flip promo (2) |
|---|---|---|---|---|---|
| Length, s | 11 to 86, **21** | 25 to 72, **47** | 44 to 147, **55** | 6 to 56, **12** | 16 to 18 |
| Cuts in 10 s | 0 to 1.4, **0.8** | 0.6 to 9.7, **1.9** | 3.8 to 7.6, **5.5** | 0 to 7.3, **4.6** | 15 to 17 |
| Length of a shot, s | 2.3 to 16, **6.2** | 0.6 to 9.9, **2.8** | 0.9 to 2, **1.1** | 0.9 to 14, **1.8** | 0.45 |
| Time spent in shots of 5 s or more | 65 to 100%, **90** | 0 to 100%, **65** | 0 to 59%, **22** | 0 to 100%, **10** | 0 |
| Time in motion | 54 to 98%, **83** | 71 to 95%, **84** | 88 to 96%, **93** | 57 to 70%, **62** | 81% |
| Length of a move, s | 0.3 to 1.1, **0.65** | 0.4 to 1.4, **0.67** | 0.3 to 1.1, **0.67** | 0.1 to 2.4, **1.2** | 0.7 to 1.5 |
| Length of a hold, s | 0 to 1.3, **0.64** | 0.75 to 3.2, **1.2** | 0.5 to 0.85, **0.6** | 0.6 to 1.9, **1.2** | 1.9 |
| Quiet part of the frame | 58 to 95%, **86** | 72 to 90%, **83** | 10 to 23%, **17** | 45 to 77%, **56** | 76% |
| Changes between light and dark ground | 0 to 6, **2** | 2 to 28, **8** | 4 to 14, **7** | 0 to 5, **2** | 12 to 17 |
| Sound hits a second | 2.2 to 5.7, **4.5** | 3.3 to 4.5, **4.1** | 3.9 to 4.5, **4.4** | 1.3 to 4.6, **3** | 2.8 to 3.3 |

(The remaining film, 15, is a texture loop.)

## What all of them show

- **Two families that should not be mixed:** the calm one (long shots, most of the frame quiet, things become other things) and the talking one (short shots, full frame, one voice). A film between the two usually feels undecided.
- **They arrive early and land softly.** Busiest third: first in 10 films, middle in 14, last in 7. The last third is the calmest in 17 of 31.
- **Holds are short but real.** Half of 230 holds last between 0.53 and 1.25 s.
- **Moves come in all shapes.** Of 440 moves over a quarter of a second, 46% peak early, 27% in the middle, 28% late. No single "right" curve.
- **Cuts and sound are mostly not locked.** 418 cuts in 30 films: 31% within 35 ms of a hit, 29% by chance.
- Grounds: 9 light, 9 dark, 13 in between.

## What is wrong with many of them

Good films, real faults. `doctor.py` found:
- loudness too low, too high or with peaks over the limit in 23 of 33
- steps in gradients in 19 of 33
- flashing over the limit in 6
- an ending of 3.6 to 4.4 s with nothing happening in 4 (10, 12, 22, 33)
- a blank first frame in 3 (04, 17, 19)

You can beat all of these by checking.

## Cautions

- A library that one person collected because they like it. It shows a taste, not an average of the industry.
- Many came through social apps, which compress and sometimes change the loudness. Some faults may be the app's, not the maker's.
- "Motion" and "quiet" are measured on brightness in small tiles. Slow colour changes count as still.
- Nobody has judged these films by ear. "Hits" are peaks found by a program, voices included.
- Small groups: with 2, 4 or 5 films a range is only a hint.
