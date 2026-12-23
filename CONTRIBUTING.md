# Help out

Thank you. The most useful things, easiest first:

| You have | Do this |
|---|---|
| **Five minutes** | Say one sentence to it and [show what came out](https://github.com/dev-bello/motion-design-director/issues), good or bad. Bad is more useful |
| **Windows or Linux** | Try it and say what broke. It was built on a Mac |
| **A film you love** | Take it apart with [`analyse-reference.md`](skills/motion-director/workflows/analyse-reference.md) and send the notes. Links and numbers only, never the film |
| **A film that breaks a rule and is good** | Send that first. A counterexample is worth more than a tenth example |
| **A move** | One file in [`kit/moves/`](skills/motion-director/kit/moves), one idea, 4 to 8 seconds, with sound, and it passes `doctor.py` |
| **Ears** | All sound here was measured and never heard. Tell us which of the [47 sounds](skills/motion-director/kit/sounds) are wrong for their job |
| **Another language or culture** | Tell us what reads differently where you live |

## Say how sure you are

Every statement in the library carries a tag. Please keep that up.

| Tag | Means |
|---|---|
| `[M]` | measured |
| `[O]` | seen on the frames |
| `[tested]` | built, rendered and looked at |
| `[C]` | craft: taught for a long time, not tested here |
| `[P]` | from a maker's own notes |
| `[R]` | from feedback on real work |
| `[I]` | worked out from what can be seen |
| `[H]` | a guess, waiting for a test |

Several films from one studio count as **one** source.

## Rules

1. **Never add other people's films, frames, music or transcripts.** Describe them and link to them.
2. New sounds, pictures and typefaces need a licence that allows any use, and a line in [`CREDITS.md`](CREDITS.md).
3. No new dependencies. Python uses its standard library and ffmpeg, JavaScript uses Node and the browser.
4. Plain words. If your neighbour would not understand it, write it again.
5. `SKILL.md` stays short. Details go into chapters.

## Before you send it

```bash
node --test tests/*.test.mjs
python3 tests/test_tools.py; python3 tests/test_sound.py; python3 tests/test_scout.py; python3 tests/test_cutout.py
node tools/build.mjs
```

The last line makes the files in `downloads/` and says when a number in the README is no longer true. How the folders fit together is in [`AGENTS.md`](AGENTS.md).

## The website and the pictures

They live on their own branch, `gh-pages`, so that installing the skill does not download films. To work on them, put that branch into the folder `docs/`:

```bash
git worktree add docs gh-pages
node tools/build.mjs                       # also refreshes docs/llms.txt, docs/sitemap.xml and docs/menu/
```

Commit there and push `gh-pages`: the site is online a minute later. Main ignores the folder.

## A new version

1. Change the version in `package.json` and `.claude-plugin/plugin.json`.
2. `node tools/build.mjs` writes the new address into the README, the website and both install buttons.
3. `npm pack`, rename the file to `motion-director.tgz`, and attach it to a release called `v` and the version, together with the two files in `downloads/`.
