# For AI agents

This repository holds **Motion Director**: a skill, a film kit and an MCP server that let an AI direct and make finished motion design.

## You were asked to make something move

Read [`skills/motion-director/SKILL.md`](skills/motion-director/SKILL.md) and follow it. It sends you to the right workflow. For a film from one sentence that is [`workflows/autopilot.md`](skills/motion-director/workflows/autopilot.md).

- Paths in the skill are relative to `skills/motion-director/`.
- Needs Node 22+, Python 3, ffmpeg and a Chromium browser. No npm packages, no keys.
- Work in the person's project folder, not in this repository.
- No terminal? [`downloads/motion-director-any-ai.md`](downloads/motion-director-any-ai.md) is the library in one file.

## You were asked to change this repository

| Where | What |
|---|---|
| `skills/motion-director/SKILL.md` | the entrance. Short. Details go into chapters |
| `skills/motion-director/knowledge/` | chapters. `principles.md` holds the evidence |
| `skills/motion-director/workflows/` | what to do, step by step |
| `skills/motion-director/kit/` | the film stage, charts, renderer, mixer, sounds, twelve moves |
| `skills/motion-director/scripts/` | the Python tools |
| `mcp/server.mjs` | the MCP server and the short command |
| `examples/` | two films, a menu, and the moving pictures of the README, all with source |
| branch `gh-pages` | the website, its films, and the pictures of the README. See `CONTRIBUTING.md` |
| `tests/` | known answers. Run them after every change |
| `tools/build.mjs` | makes `downloads/`, `docs/menu/`, `docs/llms.txt` and `docs/sitemap.xml`. Never edit those by hand |

```bash
node --test tests/*.test.mjs
python3 tests/test_tools.py; python3 tests/test_sound.py; python3 tests/test_scout.py; python3 tests/test_cutout.py
node tools/build.mjs            # then commit what it changed
```

- **No dependencies.** Python tools use the standard library and ffmpeg. JavaScript uses Node and the browser. Keep it so.
- **Never commit other people's films, frames, music or transcripts.** Links, numbers and descriptions only.
- Plain words, short sentences. A reader who is not a designer and not a programmer must be able to follow.
- Say how sure you are: measured, seen, craft or guess. A test that could not fail proves nothing.
- New sounds and pictures need a licence that allows any use, and a line in `CREDITS.md`.
