# Motion in an app or website

For buttons, menus, sheets, pages, lists, loading, onboarding: anything people *use*. Values and reasons: `knowledge/interface.md`. Read it first.

## 1. Look at what is there

- Find all movement in the code: `transition`, `animation`, `@keyframes`, `animate(`, `motion.`, `useSpring`, `withTiming`, `LayoutAnimation`, `gsap`, and the libraries in `package.json`. **Use what the project already uses.** Do not add a library for a fade.
- Find the values. Seven durations and five curves in one app is the first finding.
- Run it. Press everything twice, quickly. Slow the processor down four times. Switch on reduced motion.

## 2. Decide

Make a table before you write code. The most valuable column is "Remove".

| Where | How often seen | Job | Now | Change |
|---|---|---|---|---|
| Row menu | 100 a day | origin | fades in over 0.4 s from its middle | 0.15 s, grows from its button |
| Dashboard cards | every visit | none | fly in one after the other | **Remove** |
| Payment sent | sometimes | change | new page | the button becomes the receipt, 0.4 s |

Order of value: **remove** what is in the way → **fix** what lags, jumps or traps people → **connect** what belongs together → **delight**, in one place.

## 3. Build

1. One set of values (`knowledge/interface.md`, section 10). Everything refers to it.
2. Start from the current state, so that it can be interrupted.
3. Only `transform` and `opacity`.
4. Reduced motion in the same change, not later.
5. For every waiting state: what if the answer never comes?

Do not change behaviour, words or layout that nobody asked about. If you find something wrong there, say it.

## 4. Prove it

- Record the screen or let a browser tool record it, then: `eyes.py strip recording.mp4 frames.jpg --at 1.2 --for 0.4`. **The first frame after the press must already be different.** Look for jumps in the last frame, too.
- `eyes.py curves` shows whether it really eases the way you think.
- Open, close, open in half a second. Nothing may flicker, get stuck or be pressed twice.
- Keyboard only. Then with reduced motion.
- The project's own tests and type checks.

Say which of these you did and which you could not do.

## 5. Show it before it exists

Not sure? Make six seconds with the kit: the real screen, the real words, the interaction, once at normal speed and once slowly. It takes an hour, and the team argues about the same picture. Then give the developer the values:

```
Sheet opens   280 ms   cubic-bezier(.16,1,.3,1)   from the bottom edge, page behind goes to 0.96
Sheet closes  200 ms   the same                    finger speed is kept
Reduced       150 ms   fade only
```

**To study how good apps do it:** `scout.py refs "bottom sheet"`. Learn the behaviour, not the look.
