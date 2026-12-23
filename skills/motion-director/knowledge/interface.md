# Motion in a real interface: apps, websites, components

A film is watched once. A button is pressed ten thousand times. The craft is the same, the budget is not. Tags as in `taste.md`. Values here are craft canon [C] unless marked.

**Contents:** 1 should it move at all · 2 five jobs · 3 how long, which curve · 4 where it comes from · 5 can it be interrupted · 6 fingers · 7 waiting and failing · 8 fast on slow phones · 9 for everybody · 10 one set of values · 11 the review

## 1. Should it move at all?

| How often people see it | Then |
|---|---|
| Hundreds of times a day (typing, keyboard shortcuts, switching tabs in a tool) | No animation. It would only be delay |
| Many times a day (menus, tooltips, list changes) | Under 0.2 s, small |
| Sometimes (dialogs, drawers, moving to another page) | 0.2 to 0.4 s |
| Once (first run, a payment went through, a goal reached) | This is where delight belongs |

If you cannot name the job in one word, take it out. Removing animations is half of this work.

## 2. Five jobs

1. **Answer:** I felt your press.
2. **Origin:** this came from there, and goes back there.
3. **Change:** this *became* that. Not: this vanished and that appeared.
4. **Wait:** something is happening, and this is how far it is.
5. **Point:** look here now. Rare, and never twice for the same person.

## 3. How long, which curve

| Thing | In | Out | Curve |
|---|---|---|---|
| Press | 0.08 s down to 0.97 of its size | 0.15 to 0.2 s back | ease-out |
| Hover, focus | 0.12 s | 0.12 s, or none | ease |
| Tooltip | 0.12 s after a short wait. The next one: at once | 0.08 s | ease-out |
| Menu, dropdown, popover | 0.15 to 0.2 s | 0.12 s | `cubic-bezier(0.16,1,0.3,1)` |
| Dialog, sheet, drawer | 0.25 to 0.4 s | 0.2 s | the same, or a spring without bounce |
| Page, shared element | 0.3 to 0.45 s | | spring, no bounce |
| Toast | 0.3 s | 0.2 s | ease-out. Leaves the way it came |
| List: item added, removed, moved | 0.2 to 0.3 s | 0.15 s | spring, no bounce |

- **Arrive with ease-out.** It moves in the first frame, so it feels fast. Ease-in at the start feels like lag.
- **Leaving is faster than arriving.**
- Above 0.5 s an interface feels slow, except when a finger is moving it.
- Large things take longer than small things. A phone sheet needs more time than a tooltip.
- Bounce only where a finger threw something, or for something happy. Never for money, errors and permissions.

## 4. Where it comes from

- **Grow from the thing that was pressed.** Menu: `transform-origin` at its button. Dialog opened by a card: from that card. A dialog with no source grows from its own middle.
- Start at 0.96 of the size with opacity 0, not at 0. Nothing in life comes from a point.
- **Direction means place.** Deeper goes left, back goes right, and that never changes. Sheets come from the edge they live on, and leave by it.
- When a thing exists in both states, move the thing: same photo, same title. In a browser: View Transitions with one `view-transition-name` for each thing. In React: `layoutId` in Motion.
- The rest of the page moves less than the thing people are looking at.

## 5. Can it be interrupted?

People press again before it is finished. This is where most animation breaks.

- **Every move starts from where the thing is now,** not from where it should have been. CSS transitions and springs do this. CSS keyframes do not: they jump back to the start.
- Never block input until an animation is over. The next press counts at once.
- Open, close, open, quickly: try it. Then try it on the slowest phone you have.
- Leaving elements must not catch clicks (`pointer-events: none`, or `inert`).
- Two presses must not mean two payments. Motion is not a lock: the server decides.

## 6. Fingers

- While the finger is down, the thing sits exactly under it. No easing, no delay.
- **On release, keep the speed.** Give the spring the velocity the finger had.
- **Decide by where it would land, not by where it is.** Landing place = position + speed × 0.5 s, roughly, for a flick. A quick short flick then closes a sheet as well as a slow long drag.
- Past the end it follows less and less, like rubber. Then it comes back without bounce.
- A gesture always has a button that does the same.

## 7. Waiting and failing

- Under about 0.3 s: show nothing. A flashing spinner feels slower than none.
- Longer: grey shapes in the exact size of what is coming, so that nothing jumps.
- Longer than about 4 s: say what is happening. If you know how much, show how much. **Never invent progress.**
- **Every spinner has an end.** After a limit: what went wrong, what is safe ("you have not been charged"), and a button that helps.
- Show success only when the server said so. Until then: "sending".
- An error does not shake the whole form. It appears next to the field, stays, and tells people what to do.

## 8. Fast on slow phones

- Move only `transform` and `opacity`. Width, height, top, margins make the browser lay out the page again on every frame.
- A changing size: measure before and after, then move with `transform` and undo the stretch (called FLIP). Motion and View Transitions do it for you.
- Large blurs, big shadows and masks cost most. Never animate the blur radius of a large area. Fade between two states instead.
- `will-change` just before, removed after. On everything it slows everything.
- In React: do not put a value that changes sixty times a second into state. Use a motion value, a ref or CSS.
- Off screen: stop. Loops in hidden tabs and below the fold drain batteries.
- Test with the processor slowed four times in the browser's tools. That is an ordinary phone.

## 9. For everybody

- `prefers-reduced-motion: reduce`: replace travel, zoom and parallax by a short fade. Keep the feedback. "Reduced" is not "none".
- Anything that starts by itself, runs longer than 5 seconds and sits next to other content needs a pause button (WCAG 2.2.2).
- No more than three flashes in a second (WCAG 2.3.1).
- Motion is never the only message: say it in text, and tell screen readers (`role="status"`).
- Move the keyboard focus into what opened, and back to the button when it closes.

```css
@media (prefers-reduced-motion: reduce) {
  *, ::before, ::after { animation-duration: 1ms !important; animation-iteration-count: 1 !important; scroll-behavior: auto !important; }
  .sheet, .dialog, .page { transition: opacity .15s !important; transform: none; }
}
```

## 10. One set of values

Put them in one place, and allow nothing else.

```css
:root {
  --out: cubic-bezier(.16, 1, .3, 1);      /* arrives */
  --in-out: cubic-bezier(.65, 0, .35, 1);  /* moves from place to place */
  --press: 80ms; --small: 150ms; --panel: 280ms; --page: 380ms;
}
.menu { transform-origin: var(--from, top left); transition: opacity var(--small) var(--out), transform var(--small) var(--out); }
.menu[data-closed] { opacity: 0; transform: scale(.96); transition-duration: 100ms; pointer-events: none; }
.button:active { transform: scale(.97); transition: transform var(--press); }
```

```tsx
// React, with Motion. The same card in the list and open: the eye never has to search.
<motion.article layoutId={`card-${id}`} transition={{ type: "spring", duration: 0.4, bounce: 0 }}>
  <motion.img layoutId={`photo-${id}`} src={photo} alt={title} />
</motion.article>
```

**A brand has one movement,** as it has one typeface. Decide how it arrives, how it leaves and how it answers. Then the app, the website and the film feel like one thing (`logos.md`).

## 11. The review

| Look for | Then |
|---|---|
| `transition: all` | Name the properties. "All" animates what you did not mean |
| Ease-in on something that arrives | Ease-out |
| Scale from 0 | From 0.96, with opacity |
| Grows from its middle although a button opened it | Origin at the button |
| Longer than 0.3 s on something used all day | Shorter, or gone |
| Everything on the page fades up while scrolling | Remove it. Keep one moment, if any |
| Keyframes on something people toggle | Transition or spring |
| No reduced-motion rule | Add one |
| A spinner without an end | A limit, a sentence, a button |
| The film shows the button moving in another way | Change one of them |

**To study real apps:** `scout.py refs "bottom sheet"` finds recordings in the Open UI collection with notes on how they behave. `eyes.py strip` shows every frame, `eyes.py curves` draws the easing. Learn the behaviour. The look belongs to its makers.

**Want to show it before building it?** Make the interaction as a six-second film with the kit. It costs an hour, and everybody sees the same thing.
