<a href="https://dev-bello.github.io/motion-design-director/"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/a-dot-can.webp" width="100%" alt="A motion design film made by an AI with Motion Director. One orange dot falls onto the word fall, stretches into a button, hides in the letter i, becomes a switch, a song, a price, a place on a map and one face in a crowd, then fills the room and stops."></a>

<div align="center">

# Motion Director

### Motion design for any AI. One sentence in, a finished film out.

A free **skill** and **MCP server** for Claude, Codex, Cursor, Gemini CLI and every other AI agent.<br>
It has the idea, finds the pictures, data, music and sounds, animates, renders, and checks its own work.

[![Agent skill](https://img.shields.io/badge/agent-skill-FF4B1F?style=flat-square&labelColor=121214)](#-install)
[![MCP server](https://img.shields.io/badge/MCP-server-FF4B1F?style=flat-square&labelColor=121214)](#-install)
[![No keys, no accounts](https://img.shields.io/badge/keys_and_accounts-none-FF4B1F?style=flat-square&labelColor=121214)](#-what-it-finds-by-itself)
[![License: MIT](https://img.shields.io/badge/license-MIT-FF4B1F?style=flat-square&labelColor=121214)](LICENSE)

**[▶ Watch with sound](https://dev-bello.github.io/motion-design-director/)** &nbsp;·&nbsp; [See it in action](#-see-it-in-action) &nbsp;·&nbsp; [Install](#-install) &nbsp;·&nbsp; [What to say](#-what-to-say) &nbsp;·&nbsp; [Questions](#-questions)

</div>

<br>

## 🎥 See it in action

The whole brief was one sentence:

> **A short film that makes people stop throwing food away.**

<a href="https://dev-bello.github.io/motion-design-director/#bread"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/one-second.webp" width="100%" alt="The finished film. A crust that looks like the surface of a planet: This is not Mars. A lamp goes on: It's bread. The years run from 1490 BC to 2026: Nobody threw it away. Then: We throw away a billion meals a day. In exactly one second 11,574 loaves fall into the picture. Too old to eat. Yours isn't."></a>

Nobody told it what to show. This is what it did with the sentence, by itself:

<img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/making-of.webp" width="100%" alt="Six steps from one sentence to a film: the sentence is typed; a billion meals a day from the UN Environment Programme is worked out as 11,574 a second; four free museum photos are found and one is chosen; the loaf is cut out of its background; a lamp moves around it and lights it from every side; 114 sounds are placed on the timeline.">

The bread is real: about 3,500 years old, [photographed by The Met](https://www.metmuseum.org/art/collection/search/548984), free for any use. The number is from the [United Nations](https://www.unep.org/resources/publication/unep-food-waste-index-report-2024). No AI pictures, no template, no paid library. [All of its code](examples/one-second) is here.

<br>

## 🧩 Twelve moves to start from

Small finished films with sound, one idea in one file. Say what should be in them, or open the code.

<table>
<tr>
<td width="33%"><a href="skills/motion-director/kit/moves/match.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/match.webp" alt="Match cut animation: a circle in the same spot is a coffee, a wheel, a record and a moon"></a><br><b>Match cut</b><br><sub>One circle, one whole day.</sub></td>
<td width="33%"><a href="skills/motion-director/kit/moves/through.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/through.webp" alt="Kinetic typography transition: the camera flies through the letter o into the next scene"></a><br><b>Through the letter</b><br><sub>The next scene was already inside.</sub></td>
<td width="33%"><a href="skills/motion-director/kit/moves/freeze.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/freeze.webp" alt="3D freeze frame: flying cards stop in the air while the camera moves around one red card"></a><br><b>Freeze</b><br><sub>Time stops. The camera does not.</sub></td>
</tr>
<tr>
<td><a href="skills/motion-director/kit/moves/pullback.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/pullback.webp" alt="Pull back animation: from a woman reading at a window to the building, the city, and the full stop of a sentence"></a><br><b>Pull back</b><br><sub>A window, a city, a full stop.</sub></td>
<td><a href="skills/motion-director/kit/moves/become.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/become.webp" alt="UI animation: a send button becomes its own progress and then its own receipt"></a><br><b>Become</b><br><sub>A button turns into its result.</sub></td>
<td><a href="skills/motion-director/kit/moves/people.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/people.webp" alt="Animated chart: 800 dots are a crowd, then a bar chart, then one single person"></a><br><b>People</b><br><sub>Every dot is somebody.</sub></td>
</tr>
<tr>
<td><a href="skills/motion-director/kit/moves/glass.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/glass.webp" alt="Liquid glass animation: a lens slides over the words morning, noon, evening and night while the light changes"></a><br><b>Glass</b><br><sub>It bends what is behind it.</sub></td>
<td><a href="skills/motion-director/kit/moves/speak.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/speak.webp" alt="Kinetic typography: a sentence builds at the speed of speech, then one word fills the screen"></a><br><b>Speak</b><br><sub>Words at the speed of speech.</sub></td>
<td><a href="skills/motion-director/kit/moves/focus.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/focus.webp" alt="Depth of field animation: the focus walks from one floating app card to the next"></a><br><b>Focus</b><br><sub>The lens does the pointing.</sub></td>
</tr>
<tr>
<td><a href="skills/motion-director/kit/moves/hundred.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/hundred.webp" alt="Animated map: one hundred dots leave the world map and form a square, 18 of them light up"></a><br><b>A hundred of us</b><br><sub>A map becomes a number.</sub></td>
<td><a href="skills/motion-director/kit/moves/mark.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/mark.webp" alt="Logo animation: two half circles roll towards each other and become the logo"></a><br><b>The mark</b><br><sub>A logo that explains itself.</sub></td>
<td><a href="skills/motion-director/kit/moves/scale.html"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/moves/scale.webp" alt="Animated line chart: solar power grows out of the top of the chart and the scale opens to hold it"></a><br><b>The scale opens</b><br><sub>The chart cannot hold it.</sub></td>
</tr>
</table>

<br>

## 🎛️ Everything motion design is

<img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/twenty-four.webp" width="100%" alt="The 24 parts of motion design, each shown by the same orange dot: timing, curves, weight, wind-up, follow-through, arcs, becoming, match cut, order, rhythm, camera, focus, depth, light, type, data, sound, colour, reveal, loop, crowds, glass, interface and stillness.">

<div align="center">

[Timing](skills/motion-director/knowledge/timing.md) · [Transitions](skills/motion-director/knowledge/transitions.md) · [Type](skills/motion-director/knowledge/type.md) · [Camera](skills/motion-director/knowledge/camera.md) · [Light and colour](skills/motion-director/knowledge/frame.md) · [Sound](skills/motion-director/knowledge/sound.md) · [Mood](skills/motion-director/knowledge/vibes.md) · [Charts](skills/motion-director/knowledge/data.md) · [Logos](skills/motion-director/knowledge/logos.md) · [Interfaces](skills/motion-director/knowledge/interface.md) · [Products](skills/motion-director/knowledge/product.md) · [People](skills/motion-director/knowledge/people.md) · [Story](skills/motion-director/knowledge/story.md) · [Taste](skills/motion-director/knowledge/taste.md) · [Wow](skills/motion-director/knowledge/wow.md) · [Safety](skills/motion-director/knowledge/safety.md)

</div>

27 chapters, readable for people too. Behind them are 74 principles, and [each one says how sure it is](skills/motion-director/knowledge/principles.md): measured on real films, seen, craft, or a guess.

<br>

## 👆 UI animation too

The same menu, twice. Left, the way it usually comes out. Right, directed.

<a href="https://dev-bello.github.io/motion-design-director/#interface"><img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/menu.webp" width="100%" alt="UI animation, before and after. Left, by default: the menu fades in below the button, and a message appears at the bottom of the screen, far from the finger. Right, directed: the share button itself opens into the menu, closes again, and says Copied, right where the finger is."></a>

The button becomes the menu, and the menu becomes the answer, right where your finger is. You can turn it around in the middle, it works with a keyboard, and it is plain CSS. **[Press them both](https://dev-bello.github.io/motion-design-director/#interface)** or [read the code](examples/menu).

<br>

## 🔬 It checks its own work

It never saw its film. So it takes it apart: frame by frame, movement by movement, sound by sound.

<img src="https://raw.githubusercontent.com/dev-bello/motion-design-director/gh-pages/media/anatomy.webp" width="100%" alt="The first film taken apart: eight frames, a graph of how much moves, the sound wave with the name of every sound effect, and seven checks passed with 0 to fix.">

```text
$ python3 doctor.py a-dot-can.mp4
  LOOK  flashing       a small area changes from light to dark more than 3 times a second
                       from 0:01.12, over about 3% of the frame
  OK    single frames  no stray frames
  OK    stutter        moves have no repeated frames
  OK    gradients      smooth
  OK    loudness       -14.6 LUFS (target -14), highest peak -1.3 dB
  0 to fix, 1 to look at. This checks for faults, not for quality:
  watch it with the sound on, then off.
```

<br>

## 🚀 Install

**One line, for about 80 AI agents:** Claude Code, Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot and many more.

```bash
npx skills add dev-bello/motion-design-director
```

[![Add to Cursor](https://img.shields.io/badge/Add_to-Cursor-121214?style=for-the-badge&logo=cursor&logoColor=white)](https://cursor.com/install-mcp?name=motion-director&config=eyJjb21tYW5kIjoibnB4IiwiYXJncyI6WyIteSIsImh0dHBzOi8vZ2l0aHViLmNvbS9kZXYtYmVsbG8vbW90aW9uLWRlc2lnbi1kaXJlY3Rvci9yZWxlYXNlcy9kb3dubG9hZC92Mi4wLjEvbW90aW9uLWRpcmVjdG9yLnRneiJdfQ==)
[![Add to VS Code](https://img.shields.io/badge/Add_to-VS_Code-121214?style=for-the-badge&logo=githubcopilot&logoColor=white)](https://vscode.dev/redirect/mcp/install?name=motion-director&config=%7B%22command%22%3A%22npx%22%2C%22args%22%3A%5B%22-y%22%2C%22https%3A%2F%2Fgithub.com%2Fdev-bello%2Fmotion-design-director%2Freleases%2Fdownload%2Fv2.0.1%2Fmotion-director.tgz%22%5D%7D)

<details>
<summary><b>Claude Code</b>, as a plugin</summary><br>

```text
/plugin marketplace add dev-bello/motion-design-director
/plugin install motion-director@dev-bello
```

Then just ask for something that moves. To be sure it is used, start with `/motion-director`.
</details>

<details>
<summary><b>The Claude app</b> (web, desktop), without a terminal</summary><br>

1. Download **[motion-director.zip](https://github.com/dev-bello/motion-design-director/raw/main/downloads/motion-director.zip)**. Do not unzip it.
2. Open [claude.ai/plugins](https://claude.ai/plugins), choose **Add**, then **Upload plugin**, and give it the zip. In the older menu it is *Customize → Skills → + → Create skill → Upload a skill*.
3. If it asks: *code execution and file creation* must be on, under Settings → Capabilities.

There it can direct, write and judge. Rendering a film needs a computer with the programs below.
</details>

<details>
<summary><b>Any app that speaks MCP</b> (Claude Desktop, Cursor, Windsurf, VS Code, Codex …)</summary><br>

```json
{ "mcpServers": { "motion-director": { "command": "npx", "args": ["-y", "https://github.com/dev-bello/motion-design-director/releases/download/v2.0.1/motion-director.tgz"] } } }
```

In Claude Code: `claude mcp add motion-director -- npx -y https://github.com/dev-bello/motion-design-director/releases/download/v2.0.1/motion-director.tgz`

MCP is a common plug between AI apps and tools. This one gives your AI 13 tools: find and take material, cut out, describe a sound, start a film, look at it, render it, check it, and read the library.
</details>

<details>
<summary><b>ChatGPT, Gemini, Grok, DeepSeek, or any other chat</b></summary><br>

Download **[motion-director-any-ai.md](https://github.com/dev-bello/motion-design-director/raw/main/downloads/motion-director-any-ai.md)** and attach it to a chat. It is the whole library in one file. You get the idea, the timing, the sound list and the finished page as code.
</details>

<details>
<summary><b>What your computer needs</b> to render films</summary><br>

[Node.js](https://nodejs.org) 22 or newer, [Python](https://www.python.org) 3, [ffmpeg](https://ffmpeg.org), and Chrome, Edge or Brave. Nothing else to install, nothing is uploaded.

```bash
brew install node python ffmpeg                                          # Mac
winget install OpenJS.NodeJS Python.Python.3.13 Gyan.FFmpeg              # Windows
sudo apt install nodejs python3 ffmpeg chromium                          # Linux: check that node is 22 or newer
```

Built and tested on a Mac. Windows and Linux should work and have not been tried: [tell me](https://github.com/dev-bello/motion-design-director/issues) what happens.
</details>

<br>

## 💬 What to say

One sentence is enough. It decides the rest and tells you what it assumed.

| Say | Get |
|---|---|
| *"Make a launch film for my app. The code is in this folder."* | A product film with your real screens, colours and words |
| *"Animate our logo."* | A logo animation that explains the mark, ready for video and web |
| *"Turn this sentence into a reel."* | Kinetic typography, tall, at the speed of speech |
| *"Show how fast solar power grew."* | An animated chart from real data, with its source |
| *"This menu feels cheap. Fix how it moves."* | UI animation in your own code: CSS, Motion, GSAP, React |
| *"What is wrong with film.mp4?"* | A critique with exact times and exact fixes |
| *"How did they do this? clip.mp4"* | A motion study: timing, curves, cuts, sound |
| *"Find a free, warm song for 40 seconds."* | Music that fits, checked for tempo and mood, with the credit to write |

<br>

## 🧭 What it finds by itself

No key, no account, no bill. Only licences that allow changes and commercial use, and the credits are written for you.

| | Where it looks |
|---|---|
| **Pictures** | The Met, Smithsonian, Cleveland Museum of Art, Wellcome Collection, NASA, Wikimedia Commons, WordPress Photos, Openverse |
| **Film** | NASA, Internet Archive, Wikimedia Commons. With your own free key also Pexels and Pixabay |
| **Music** | Incompetech, ccMixter, Openverse. It measures tempo, key and mood, and finds the best 40 seconds |
| **Sounds** | 47 built in, free for any use. Then Freesound and Wikimedia Commons |
| **Numbers and maps** | Our World in Data, geoBoundaries, Natural Earth |
| **Icons and typefaces** | Iconify, Google Fonts, checked against the letters of your language |
| **Ideas to study** | [Open UI](https://github.com/21ar/open-ui), Are.na, and any clip you give it |

<br>

## ❓ Questions

<details>
<summary><b>Does it use an AI video generator?</b></summary><br>
No. Your AI writes the film as code, and your own computer renders it. So text stays sharp, numbers stay right, your logo stays your logo, and "make it blue" changes one word and not the whole film. If you want generated footage inside a film, there is <a href="skills/motion-director/knowledge/generated.md">a chapter for it</a>.
</details>

<details>
<summary><b>Do I need After Effects, or to know how to code?</b></summary><br>
No. You talk, it makes the film. If you already work in After Effects, DaVinci Resolve, Remotion, GSAP, Motion or CSS, it gives you the timing and the curves for that tool.
</details>

<details>
<summary><b>What is a skill? What is an MCP server?</b></summary><br>
A skill is a folder of knowledge and tools that an AI opens when a task needs it, like a handbook for a new colleague. An MCP server is a small program that gives an AI app new buttons to press. This repository is both. Most people only need the one line under <a href="#-install">Install</a>.
</details>

<details>
<summary><b>Is it free? May I sell what I make?</b></summary><br>
Yes and yes. MIT licence: use it, change it, use it for clients. Pictures and music that it finds have their own licences. It only takes ones that allow commercial use, and writes down who must be named. You need your own AI, and that may cost something.
</details>

<details>
<summary><b>Can it also do interface motion?</b></summary><br>
Yes: menus, sheets, page transitions, loading, small reactions. With springs that can be interrupted, a calm version for people who asked for less motion, and speed that does not make a phone stutter. See <a href="skills/motion-director/knowledge/interface.md">the interface chapter</a>.
</details>

<details>
<summary><b>Where does the taste come from?</b></summary><br>
From more than fifty films that were taken apart frame by frame, from the notes that makers published about their own work, and from what failed on the way. None of those films is in this repository. They belong to their makers.
</details>

<details>
<summary><b>Who sees my files?</b></summary><br>
Nobody new. Everything is made on your computer. Only search words go out, to the sources in the table above. The MCP server works in one folder and never opens hidden files. Your AI app has its own rules: read them too.
</details>

<br>

## ⚖️ Honest limits

- **It cannot hear.** It measures sound and reads what others wrote about it. You have ears: use them before you publish.
- **It checks for faults, not for taste.** Two films of the same sentence can differ a lot. Say what you don't like, and it changes that.
- **Free modern footage is rare.** Without your own free Pexels key it finds nature, science, space and history more easily than an office in 2026.
- **Real 3D and acting characters** need other tools. It knows the rules, but it has no hands for them.

<br>

<div align="center">

**[Look inside](skills/motion-director)** &nbsp;·&nbsp; **[For AI agents](AGENTS.md)** &nbsp;·&nbsp; **[Help out](CONTRIBUTING.md)** &nbsp;·&nbsp; **[Credits](CREDITS.md)** &nbsp;·&nbsp; **[MIT licence](LICENSE)**

<sub>An independent project. Not made or endorsed by Anthropic, OpenAI, Google, Cursor or any film studied here.</sub>

### ⭐ If it made you look twice, give it a star. That is how the next person finds it.

</div>
