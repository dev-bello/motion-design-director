# The first tests, in Remotion

Nine small pieces that tested the first version of the library in [Remotion](https://www.remotion.dev/) (video made with React). They still run, and they are a good start if you work in React. For new films use the kit: [`examples/a-dot-can`](../a-dot-can), [`examples/one-second`](../one-second) and the [twelve moves](../../skills/motion-director/kit/moves).

| | | |
|---|---|---|
| <img src="pictures/flip-pay.gif" width="250" alt="A payment card flips over and becomes a green Paid card"><br>`FlipPay`: a flip as a change of state (P-004, P-005) | <img src="pictures/trust-moment.gif" width="250" alt="The background dims, a payment dialog stays sharp, a check mark draws in"><br>`TrustMoment`: dim the world, keep the decision sharp (P-039) | <img src="pictures/product-wipe.gif" width="250" alt="A phone rises and covers the words Pay it"><br>`ProductWipe`: the product is the wipe (P-009) |
| <img src="pictures/slot-pill.gif" width="250" alt="A pill changes its word and its width"><br>`SlotPill`: a container that changes (P-019) | <img src="pictures/material.gif" width="250" alt="A coin drops hard, a sheet of paper flutters"><br>`Material`: weight decides the movement (P-028) | <img src="pictures/blur-swap.gif" width="250" alt="A card scrolls with motion blur and arrives with new content"><br>`BlurSwap`: change it where nobody can see (P-004) |
| <img src="pictures/word-build.gif" width="250" alt="Get paid the same day, built word by word"><br>`WordBuild`: weight in reading order (P-002, P-015) | <img src="pictures/triplet.gif" width="250" alt="Tap it, hold it, own it"><br>`Triplet`: three beats, the third one matters (P-011) | <img src="pictures/handoff-comparison.gif" width="250" alt="The same zoom twice: speeding up into the cut, and slowing down"><br>`HandoffZoom`: hand over while speeding up (P-012, P-013) |

```bash
npm install
npx remotion studio src/index.ts                          # preview in the browser
npx remotion render src/index.ts FlipPay out/flip-pay.mp4
```

What they found is in [`knowledge/tests.md`](../../skills/motion-director/knowledge/tests.md). Remotion is free for people and small teams, larger companies need [a licence](https://www.remotion.dev/docs/license). All designs are original.
