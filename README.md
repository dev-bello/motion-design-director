<div align="center">

# 🎬 Motion Director

### Teach Claude to think like a motion designer.

**A free, open-source [Claude skill](#-wait-whats-a-skill) built by studying real motion graphics frame by frame,**<br>
**measuring them, and testing the findings in real renders.**

<br>

[![Claude Skill](https://img.shields.io/badge/Claude-Skill-D97757?style=for-the-badge&logo=anthropic&logoColor=white)](#-install-in-2-minutes)
[![Principles](https://img.shields.io/badge/principles-44-16181d?style=for-the-badge)](skills/motion-director/knowledge/principles.md)
[![References](https://img.shields.io/badge/references_studied-23-ff5a1f?style=for-the-badge)](skills/motion-director/knowledge/refs)
[![License: MIT](https://img.shields.io/badge/license-MIT-1f9d55?style=for-the-badge)](LICENSE)

[![GitHub stars](https://img.shields.io/github/stars/dev-bello/motion-director?style=social)](https://github.com/dev-bello/motion-director/stargazers)

<br>

<img src="assets/handoff-comparison.gif" width="640" alt="The same zoom transition twice. Left: it speeds up into the cut and flows into the next scene. Right: it slows down and stalls on a flat orange screen.">

<sub><b>One finding, tested:</b> the same transition, one setting changed. Speeding up <i>into</i> a cut flows; slowing down stalls.<br>Motion Director knows the difference, and why.</sub>

<br><br>

**[Install](#-install-in-2-minutes)** · **[See it in action](#-see-it-in-action)** · **[What can I use it for?](#-what-can-i-use-it-for)** · **[How it works](#-how-it-works)** · **[FAQ](#-faq)**

</div>

<br>

> [!TIP]
> **⭐ If this saves you time or makes your videos better, please star the repo.** It's free, it takes one click, and it's the only way I know people want more of this (more references, more tests, more skills).

<br>

## 🤔 Wait, what's a "skill"?

If you've never used one, here's the short version.

**Claude** is an AI assistant (made by Anthropic). A **skill** is a folder of instructions and knowledge that Claude can load when a task needs it, a bit like handing a new colleague a detailed playbook before they start.

Without this skill, if you ask Claude to *"make a launch video for my app"*, you get generic motion: things fade in, things slide, maybe a bounce. **With** this skill, Claude:

- 🎯 asks what each movement is *for* before animating it
- 🔀 designs transitions from the **relationship between two scenes** instead of picking a preset wipe
- ⏱️ uses measured timing (how many frames, which speed curve) instead of guessing
- 🧪 checks its own renders frame by frame, and catches its own bugs
- 🚫 avoids the clichés that make videos look like every other "AI product" ad

You don't need to know any of the jargon. Talk to Claude normally; the skill does the rest.

<br>

## 🎞️ See it in action

Every clip below was **made with this skill**: an original design, rendered in [Remotion](https://www.remotion.dev/), then inspected frame by frame. Each one demonstrates a principle the skill teaches.

<table>
<tr>
<td align="center" width="33%">
<img src="assets/flip-pay.gif" width="260" alt="A payment card flips over and becomes a green Paid confirmation"><br>
<b>Flip as a state change</b><br>
<sub>The content swaps at the exact moment the card is edge-on. You never see the "cut".</sub>
</td>
<td align="center" width="33%">
<img src="assets/trust-moment.gif" width="260" alt="The background dims, a payment dialog stays sharp, the user confirms, a check mark draws in"><br>
<b>The trust moment</b><br>
<sub>For money apps: dim the world, keep the decision sharp, hold, then confirm.</sub>
</td>
<td align="center" width="33%">
<img src="assets/product-wipe.gif" width="260" alt="A phone rises from below and covers the words Pay it"><br>
<b>The product is the wipe</b><br>
<sub>The claim gets covered by its proof. No extra transition needed.</sub>
</td>
</tr>
<tr>
<td align="center">
<img src="assets/slot-pill.gif" width="260" alt="Send followed by an orange pill whose word changes and whose width adjusts"><br>
<b>Morphing container</b><br>
<sub>Your eye stays anchored while the words roll and the pill resizes.</sub>
</td>
<td align="center">
<img src="assets/material.gif" width="260" alt="A heavy coin drops and lands hard; a light paper flutters down"><br>
<b>Material defines motion</b><br>
<sub>Same drop, two materials: heavy lands hard, light drifts and tumbles.</sub>
</td>
<td align="center">
<img src="assets/blur-swap.gif" width="260" alt="A card scrolls up with motion blur and arrives showing new content"><br>
<b>Swap hidden in the blur</b><br>
<sub>The screen changes during the motion blur, so it reads as a single scroll.</sub>
</td>
</tr>
<tr>
<td align="center">
<img src="assets/word-build.gif" width="260" alt="Get paid the same day builds word by word with same day in orange"><br>
<b>Emphasis in reading order</b><br>
<sub>Words land 3 frames apart; weight and colour, not size, carry the key words.</sub>
</td>
<td align="center">
<img src="assets/triplet.gif" width="260" alt="Tap it, Hold it, Own it, with the last on orange"><br>
<b>The triplet</b><br>
<sub>Three identical beats build a rhythm. The third carries the payload.</sub>
</td>
<td align="center">
<img src="assets/handoff-comparison.gif" width="260" alt="Side-by-side comparison of two zoom transitions"><br>
<b>Hand-offs speed up</b><br>
<sub>A transition into a new scene should end <i>fast</i>. The new scene does the slowing down.</sub>
</td>
</tr>
</table>

<div align="center"><sub>All demo source code is in <a href="examples/remotion-tests"><code>examples/remotion-tests</code></a>. Copy it, change it, learn from it.</sub></div>

<br>

## 🚀 Install in 2 minutes

Pick where you use Claude. You only need **one** of these.

<details open>
<summary><b>🖥️ Option A: Claude Code</b> (the Code tab in the Claude desktop app, or the <code>claude</code> terminal command)</summary>

<br>

**Step 1. Download this repo.** Open your terminal (on Mac: press <kbd>⌘</kbd> + <kbd>Space</kbd>, type "Terminal", press Enter) and paste:

```bash
git clone https://github.com/dev-bello/motion-director.git
```

> Don't have `git`? Click the green **Code** button at the top of this page → **Download ZIP**, then unzip it.

**Step 2. Copy the skill into Claude's skills folder.**

On **Mac / Linux**:

```bash
mkdir -p ~/.claude/skills && cp -R motion-director/skills/motion-director ~/.claude/skills/
```

On **Windows** (PowerShell):

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills"; Copy-Item -Recurse motion-director\skills\motion-director "$HOME\.claude\skills\"
```

**Step 3. Start a new Claude Code session.** That's it. The skill loads automatically when your request is about motion.

> **Want it for one project only?** Copy the folder into `.claude/skills/` inside that project instead.
>
> **How to remove it:** delete the `motion-director` folder from `~/.claude/skills/`.

</details>

<details>
<summary><b>💬 Option B: claude.ai</b> (the regular chat on the web or desktop app)</summary>

<br>

1. Download **[`downloads/motion-director.zip`](downloads/motion-director.zip)** (click it, then the download button). **Don't unzip it.**
2. On [claude.ai](https://claude.ai), open **Settings → Capabilities** and find **Skills**.
   - If it's greyed out, switch on **code execution / file creation** first.
3. Click **Upload skill**, choose the zip, and make sure **motion-director** is switched on.

> **Note:** on claude.ai, the video-measuring scripts usually can't run (they need ffmpeg on your computer). Claude says so openly and works from the screenshots and descriptions you give it. Everything else (planning, critique, timing advice) works fully.

</details>

### ✅ Check that it works

Ask Claude:

```text
Using the motion-director skill, how should a "payment successful" animation move, and why?
```

If the answer mentions things like *swapping content at an occluded moment*, *exits faster than entrances* or *no bounce on money confirmations*, you're all set. 🎉

> **Tip:** Claude decides on its own when to use a skill. If it doesn't kick in, start your message with **`/motion-director`** (Claude Code) or say *"use the motion-director skill"*.

<br>

## 💡 What can I use it for?

| You want to… | Just say something like… | What the skill brings |
|---|---|---|
| 🚀 **Make a product launch video** | *"Plan a 15-second launch video for our new instant-transfer feature."* | Three genuinely different concepts, a timing table, a plan for every transition, a trust beat for money flows |
| ✨ **Animate a logo** | *"Animate our logo. Here's why it's shaped this way…"* | Motion that explains the logo's idea, not a generic spin-and-glint |
| 🔤 **Do kinetic typography** | *"Turn this 20-word manifesto into a reel."* | Which words carry the meaning, the stagger timing, one "type does what it says" moment |
| 📚 **Make an explainer** | *"60-second explainer on how escrow protects buyers."* | One physical metaphor per sentence, cuts timed to speech, a recurring visual callback |
| 🔀 **Design transitions** | *"Connect these 5 app screens seamlessly."* | A designed bridge between each pair of screens, and where to hide each swap |
| 🔍 **Study a reference video** | *"Break down this video's motion frame by frame."* | Beat timeline, measured durations and speed curves, a reproduction plan (Claude Code) |
| 🩺 **Critique your own render** | *"Here's my render. What's wrong with it?"* | A quality rating, plus fixes like *"at 0:02, cut the exit to 6 frames"* instead of *"make it pop"* |
| 🎓 **Learn motion design** | *"Give me an exercise to practise easing."* | Drills built from the research, with what to look for |

### Works with your tools

The principles don't depend on any one tool. The skill gives you exact values for:

| | Tool | What you get |
|---|---|---|
| ⚛️ | **Remotion** (React video) | `Easing.bezier(...)`, `spring()` configs, ready-to-run examples |
| 🌐 | **CSS / Framer Motion** | `cubic-bezier()` values, spring settings |
| 🎛️ | **DaVinci Resolve / Fusion** | How to shape curves in the spline editor |
| 🧩 | **Tesseract, After Effects, others** | The principle plus the timing in frames, which carry over to any keyframe tool |

<br>

## 🧠 How it works

```mermaid
flowchart LR
    A["🎞️ 23 reference videos"] --> B["🔬 Frame-by-frame analysis<br/>contact sheets, cut detection,<br/>motion curves, audio timing"]
    B --> C["📏 Element tracking<br/>real speed curves<br/>from real pixels"]
    C --> D["📚 44 principles<br/>each tagged with evidence<br/>and counterexamples"]
    D --> E["🧪 Render tests<br/>rebuild in Remotion,<br/>inspect, fix, re-render"]
    E --> F["🎬 Motion Director skill"]
    E -. "bugs found → new rules" .-> D
```

Most "AI design" prompts are a list of opinions. This skill is different in one way: **every rule says how strong its evidence is.**

| Tag | Meaning |
|:---:|---|
| **[O]** | Seen directly on the frames |
| **[M]** | Measured (frame counts, speed curves, audio timing) |
| **[I]** | Inferred, i.e. a likely production method, not proven |
| **[H]** | Hypothesis, still being tested |

Each principle is also marked **single** (one source), **repeated** (2–3 sources) or **established** (4+ independent sources, with no unexplained counterexample). When Claude leans on a weak rule, it's instructed to say so.

<details>
<summary><b>🔎 A real example: the skill corrected itself</b></summary>

<br>

An early analysis claimed a phone in one reference moved "smoothly at both ends" (ease-in-out), based on whole-frame motion data. The element-tracking tool then followed the phone itself and found a **fast start with a long slow-down** (ease-out). The whole-frame method had blended several overlapping movements together.

So the skill now has a rule: **never claim a speed curve without tracking the element.** That correction is in the files, with the before and after.

</details>

<details>
<summary><b>🐛 Bugs the render tests caught (now built into the skill as checks)</b></summary>

<br>

1. **Zoom aimed 27 pixels off.** At 90× zoom, that sent the target off-screen and the transition broke. → *Measure the zoom target from a rendered frame. Never guess it from layout.*
2. **Covered text popped out of view.** It was removed while its edge was still visible behind a moving object. → *Never remove a covered element while its cover is still moving.*
3. **Text touching the edges** in two demos. → *Check every render at phone size before shipping.*

</details>

<br>

## 📦 What's inside

```text
motion-director/
├── skills/motion-director/          ← 🎬 THE SKILL (this is what you install)
│   ├── SKILL.md                     ← the short entry point Claude reads first
│   ├── workflows/
│   │   ├── direct-a-brief.md        ← turn a vague idea into a motion plan
│   │   ├── analyse-reference.md     ← study any video frame by frame
│   │   └── critique.md              ← review a render with exact fixes
│   ├── knowledge/
│   │   ├── principles.md            ← 44 principles with evidence levels
│   │   ├── curves.md                ← speed curves + values for each tool
│   │   ├── combinations.md          ← 7 patterns that work together (+ clichés to avoid)
│   │   ├── quality-levels.md        ← from "basic" to "outstanding", with examples
│   │   ├── taxonomy.md              ← 22 topics, with honest coverage gaps
│   │   ├── examples.md              ← how to answer 6 kinds of brief
│   │   ├── exercises.md             ← practice drills
│   │   ├── tests.md                 ← render tests and what they found
│   │   └── refs/                    ← one evidence file per reference studied
│   └── scripts/                     ← analysis tools (ffmpeg + Python)
├── examples/remotion-tests/         ← source for every demo GIF above
├── downloads/motion-director.zip    ← ready-to-upload file for claude.ai
└── assets/                          ← the GIFs in this README
```

<details>
<summary><b>🛠️ Optional: set up the video analysis tools</b> (only for "study this reference video")</summary>

<br>

Planning, critique and advice work without any of this. These tools are only for measuring videos in **Claude Code**.

| Tool | What it does | Install (Mac) |
|---|---|---|
| `ffmpeg` | Reads video, extracts frames, measures motion and audio | `brew install ffmpeg` |
| `yt-dlp` *(optional)* | Downloads a video from a link | `brew install yt-dlp` |
| Python + OpenCV *(optional)* | Tracks one element to measure its real speed curve | `python3 -m venv .venv && .venv/bin/pip install opencv-python-headless numpy` |
| `whisper-cli` *(optional)* | Transcribes voiceover to check if cuts follow speech | `brew install whisper-cpp` + a model file |

Then ask Claude: *"Use the motion-director skill to analyse `my-reference.mp4`."*

</details>

<details>
<summary><b>▶️ Run the demos yourself</b></summary>

<br>

You need [Node.js](https://nodejs.org/) installed.

```bash
cd examples/remotion-tests
npm install
npx remotion studio src/index.ts
```

This opens a preview in your browser where you can scrub through every demo. To export one as a video:

```bash
npx remotion render src/index.ts FlipPay out/flip-pay.mp4
```

> Remotion is free for individuals and small teams. Larger companies need a paid licence, so [check their terms](https://www.remotion.dev/docs/license) before commercial use.

</details>

<br>

## 🎯 A few principles to start with

You don't need the skill to use these. They're the most useful findings, in plain English:

1. **Design each transition from the two scenes it connects.** Something in scene A should *become* scene B. If nothing can, a clean cut beats a fancy wipe.
2. **Swap content when nobody can see it:** when a card is edge-on, during a motion blur, or behind a passing object.
3. **Things leaving should be faster than things arriving.** Attention belongs to what's new.
4. **Arrivals slow down at the end; hand-offs speed up into the cut.** Pick one curve per type of move and keep it for the whole video.
5. **Build from your own product.** Use your real buttons, cards and icons as the motion vocabulary. Then no one can mistake your video for someone else's.
6. **For money, earn trust:** no bouncy confirms, show the amount clearly, hold on the decision for at least a second, and never fake a fast click.
7. **The strip test:** remove the blur, glow and particles. If the video stops working, the problem is the idea, not the effects.

<br>

## ⚖️ Honest limits

I'd rather you know these upfront:

- **The research covers 23 references.** That's a solid start, not the whole discipline. Many principles are still marked *single*.
- **Several references come from one studio**, so they count as **one** source, not many.
- **Thin areas:** true 3D and simulation, bouncy and springy motion, and sound design. The skill says so when you ask about them.
- **"Feel" is still yours to judge.** The skill measures and reasons; you decide if it *feels* right.
- **No reference videos are included.** They belong to their creators. The repo contains only descriptions, measurements and original demos.

<br>

## ❓ FAQ

<details>
<summary><b>Is it free?</b></summary><br>
Yes. MIT licence: use it, change it, use it in client work. You need your own Claude account.
</details>

<details>
<summary><b>Do I need to know how to code?</b></summary><br>
No. You can use it purely for planning and critique ("what should this transition do?"). Code only matters if you want Claude to <i>build</i> the animation, for example in Remotion.
</details>

<details>
<summary><b>Do I have to mention the skill every time?</b></summary><br>
Usually not: Claude loads it when your request is about motion. If it doesn't, start your message with <code>/motion-director</code> (Claude Code) or say "use the motion-director skill".
</details>

<details>
<summary><b>Will it make every video look the same?</b></summary><br>
It's designed to do the opposite. It pushes for ideas taken from <i>your</i> product, explicitly flags trendy clichés, and treats other studios' signature looks as things <b>not</b> to copy.
</details>

<details>
<summary><b>Is this made by Anthropic?</b></summary><br>
No. It's an independent community project and isn't affiliated with or endorsed by Anthropic. Brand and product names mentioned in the research notes belong to their owners and are used only for commentary and analysis.
</details>

<details>
<summary><b>Can I add my own references?</b></summary><br>
Yes, please! See <a href="CONTRIBUTING.md">CONTRIBUTING.md</a>. The bar is evidence: tag what you saw versus what you guessed, and never upload other people's videos.
</details>

<br>

## 🤝 Contributing

Found a counterexample? Studied a great piece of motion? Built a test that broke a rule? **That's exactly what this project needs.** Read [CONTRIBUTING.md](CONTRIBUTING.md) and open a pull request.

<br>

<div align="center">

## ⭐ Like it? Star it.

**Stars tell me this is worth expanding:** more references, more render tests, more tools covered.

<a href="https://github.com/dev-bello/motion-director/stargazers">
  <img src="https://img.shields.io/github/stars/dev-bello/motion-director?style=for-the-badge&logo=github&label=Star%20this%20repo&color=ff5a1f" alt="Star this repo">
</a>

<br><br>

<a href="https://star-history.com/#dev-bello/motion-director&Date">
  <img src="https://api.star-history.com/svg?repos=dev-bello/motion-director&type=Date" width="560" alt="Star history chart">
</a>

<br><br>

<sub>Made with obsessive frame-counting by <a href="https://github.com/dev-bello">@dev-bello</a> and Claude · MIT Licence</sub>

</div>
