# Data: numbers people can see

A chart in a report waits for the reader. A chart in a film has three seconds. Tags as in `taste.md`.

## 1. A chart in a film is one sentence

Write it first: "Four in ten never got an answer." Then draw only that. If you need a legend, an axis title and a footnote to say it, it is two scenes or it is a table.

| The sentence | Show it as |
|---|---|
| This is how big it is | The number, next to something people know the size of |
| It grew, it fell | One line, drawn from left to right, in time |
| This part of the whole | 100 people, tiles or seats, some of them coloured |
| This one is ahead | Bars, sorted. One coloured, the rest grey |
| It goes from here to there | Ribbons or dots that travel |
| It happens here | A map with one place lit |
| Each of these is a person | A crowd that becomes one face, or one dot with a name (`people.html`) |
| These two | Two shapes on the same scale, side by side |

Avoid in film: pie charts with more than three slices, 3D bars, dials, two scales in one chart, dashboards.

## 2. How to move it

- **Order:** the frame of reference first (a baseline, a year), then the data, then the point, then the words that name it.
- **Draw in the direction of time or cause.** Bars grow from their baseline, lines from the past.
- **No overshoot, ever.** A bar that swings past its value and comes back has told a lie for five frames.
- The number, the shape and the sound **stop on the same frame**.
- Count for 0.8 to 1.5 s, fast then slower, and land on the exact value. Then hold for its reading time and a little more. `count()`, with digits of one width.
- **Never change the scale silently.** Pull the camera back, so that people see the old bar become small.
- Keep identities. The dot that was a person in the crowd is the same dot in the chart.
- Grey for context, one colour for the point.
- Put labels on the things themselves. No legends.

In the kit, `charts.js` keeps these rules for you: `number`, `bars`, `line`, `hundred`, `slope`, `areas`, `map`. Two finished examples: `moves/scale.html` (a scale that opens while the line grows) and `moves/hundred.html` (a map becomes a hundred people). Real numbers come from `scout.py data`, borders from `scout.py map`.

## 3. Telling the truth

Moving pictures are more convincing than printed ones, so be stricter.

- **Bars start at zero.** Lines may not, but then say so.
- **Circles and pictures scale by area.** Twice the value is 1.41 times the width. Doubling the width shows four times.
- Equal steps of time get equal steps of space.
- Say per person or in total. They often tell opposite stories.
- "Up 50%" and "up 5 points" are different things.
- **Every number has a source and a date,** in the film if someone could be misled, and always in your notes and in the text under the video.
- Never invent a number, not even as a placeholder. Placeholders get published. Write `00` and make it red.
- Demonstration data in a product film: plausible, clearly fictional, no real person's details.
- Uncertain? Show a range, or say "about".

## 4. Dots that stand for people

- Say what one dot is ("one dot, ten families"), and keep that promise: count them in code.
- The crowd arrives together, then sorts itself. Each dot takes its own path to its own seat.
- Up to about 60 can be seen as individuals. Hundreds are a crowd. Thousands are a texture.
- Finish on one. People feel for one, not for ten thousand.

## 5. Maps

- One place lit, the rest quiet. No roads, rivers or names that nobody mentions.
- Show where we are before you go in. Zoom by multiplying (`zoom()`), and keep the shape recognisable on the way.
- **Borders are politics.** Ask the client which version is official for their audience.
- Flat world maps make the north look huge. Use an equal-area map if size is the point.
- Never show where a person lives.

## 6. For people who do not read charts

Most people. Let the voice say the number, let the picture show it with things they know, and compare it with one familiar thing. "Enough to fill this stadium twice" beats an axis.
