# Examples

| | What it is | Look at |
|---|---|---|
| [`one-second/`](one-second) | made from one sentence: *"A short film that makes people stop throwing food away."* | one photo, one camera, no cuts, a lamp that moves, 11,574 falling loaves, 114 sounds |
| [`a-dot-can/`](a-dot-can) | our own demo: motion design stripped down to one dot | three colours, no cuts, every scene is made from the one before it |
| [`menu/`](menu) | the same menu, twice: by default, and directed | UI animation in plain CSS. Open `index.html` and press |
| [`readme/`](readme) | the moving pictures in the README, and the cover | they are small films too |
| [`remotion-tests/`](remotion-tests) | the first tests, for people who work in React | nine small pieces in Remotion |

Watch the two films with sound: **[dev-bello.github.io/motion-design-director](https://dev-bello.github.io/motion-design-director/)**

Make one of them yourself. It takes a few minutes on a laptop:

```bash
KIT=skills/motion-director/kit
node $KIT/render.mjs examples/one-second/film.html                      # preview with sound: open the address it prints
node $KIT/render.mjs examples/one-second/film.html one-second.mp4       # the finished film
```

Change a word, a colour or a time in `film.js` and make it again. That is all there is to it.
