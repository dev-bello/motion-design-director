#!/usr/bin/env node
// Makes everything that is copied from somewhere else, so that it can never be out of date:
//   downloads/motion-director.zip          the skill, for apps where you upload a skill
//   downloads/motion-director-any-ai.md    the prompt and the whole library in one file, for any chat
//   docs/llms.txt, docs/sitemap.xml        for programs that read the website (docs/ is the branch gh-pages, see CONTRIBUTING.md)
//   README.md, docs/index.html             only the address of the newest package, and the two install buttons
//   docs/menu/                             the two menus of examples/menu, to press on the website
// node tools/build.mjs            node tools/build.mjs --check   says what is out of date, changes nothing
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import { fileURLToPath } from "node:url";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), ".."), skill = path.join(root, "skills/motion-director"), check = process.argv.includes("--check"), old = [];
const read = (...p) => fs.readFileSync(path.join(...p), "utf8"), SITE = "https://dev-bello.github.io/motion-design-director/", REPO = "https://github.com/dev-bello/motion-design-director";
function put(file, bytes) {
  const f = path.join(root, file), same = fs.existsSync(f) && Buffer.compare(fs.readFileSync(f), Buffer.from(bytes)) === 0; if (same) return;
  old.push(file); if (!check) { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, bytes); }
}
const files = (dir, sub = "") => fs.readdirSync(path.join(dir, sub), { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1)).flatMap((f) => (f.name.startsWith(".") || f.name === "__pycache__" ? [] : f.isDirectory() ? files(dir, path.join(sub, f.name)) : [path.join(sub, f.name)]));

// ---------- the zip: same files, same bytes, every time ----------
function zip(dir, top) {
  const parts = [], list = []; let at = 0;
  for (const f of files(dir)) {
    const data = fs.readFileSync(path.join(dir, f)), name = Buffer.from(`${top}/${f.split(path.sep).join("/")}`), packed = zlib.deflateRawSync(data, { level: 9 }), run = /\.(py|mjs)$/.test(f) && data.subarray(0, 2).toString() === "#!";
    const head = Buffer.alloc(26); head.writeUInt16LE(20, 0); head.writeUInt16LE(0x0800, 2); head.writeUInt16LE(8, 4); head.writeUInt16LE(0, 6); head.writeUInt16LE(0x5c21, 8); head.writeUInt32LE(zlib.crc32(data), 10); head.writeUInt32LE(packed.length, 14); head.writeUInt32LE(data.length, 18); head.writeUInt16LE(name.length, 22);
    const sign = Buffer.from("PK\x03\x04", "latin1"), end = Buffer.alloc(12); end.writeUInt32LE((((run ? 0o100755 : 0o100644) << 16) >>> 0), 4); end.writeUInt32LE(at, 8);
    parts.push(sign, head, name, packed); list.push(Buffer.concat([Buffer.from("PK\x01\x02\x14\x03", "latin1"), head, Buffer.alloc(4), end.subarray(2), name])); at += 4 + 26 + name.length + packed.length;
  }
  const dirs = Buffer.concat(list), tail = Buffer.alloc(18); tail.writeUInt16LE(list.length, 4); tail.writeUInt16LE(list.length, 6); tail.writeUInt32LE(dirs.length, 8); tail.writeUInt32LE(at, 12);
  return Buffer.concat([...parts, dirs, Buffer.from("PK\x05\x06", "latin1"), tail]);
}
put("downloads/motion-director.zip", zip(skill, "motion-director"));

// ---------- one file for any chat ----------
const chapters = ["taste", "wow", "story", "timing", "transitions", "type", "frame", "camera", "sound", "vibes", "data", "logos", "product", "people", "interface", "formats", "sourcing", "generated", "safety", "clients", "benchmarks", "quality-levels", "examples", "exercises", "taxonomy"];
const flows = ["autopilot", "direct-a-brief", "interface", "critique", "analyse-reference"], down = (s) => s.replace(/^(#+) /gm, "#$1 "), title = (s) => s.match(/^# (.+)$/m)[1];
const missing = fs.readdirSync(path.join(skill, "knowledge")).filter((f) => f.endsWith(".md") && !["principles.md", "tests.md"].includes(f) && !chapters.includes(f.slice(0, -3))); if (missing.length) throw new Error(`Not in the one-file version: ${missing.join(", ")}`);
const parts = [...flows.map((n) => ["workflows", n]), ...chapters.map((n) => ["knowledge", n]), ["kit", "GUIDE"]].map(([d, n]) => ({ file: `${d}/${n}.md`, text: read(skill, d, `${n}.md`).trim() }));
put("downloads/motion-director-any-ai.md", `<!-- Motion Director in one file. Give it to any AI chat as an attachment, or paste the first part as instructions. Free, MIT licence. ${REPO} -->

# Motion Director

${read(root, "tools/prompt.md").trim()}

---

# The library

Look things up here. Commands and paths belong to the full version with its tools (${REPO}): skip them if you cannot run programs. Tags show how sure a statement is: [O] seen in a film, [M] measured, [I] worked out, [H] a guess, [P] from a maker's own prompt, [R] from real review rounds, [C] craft, [tested] tried in a render.

${parts.map((p) => `- ${title(p.text)} (\`${p.file}\`)`).join("\n")}

${parts.map((p) => `---\n\n<!-- ${p.file} -->\n\n${down(p.text)}`).join("\n\n")}
`);

// ---------- for programs that read the website ----------
const VERSION = JSON.parse(read(root, "package.json")).version, PACKAGE = `${REPO}/releases/download/v${VERSION}/motion-director.tgz`, start = JSON.stringify({ command: "npx", args: ["-y", PACKAGE] });
if (JSON.parse(read(root, ".claude-plugin/plugin.json")).version !== VERSION) { console.log("package.json and .claude-plugin/plugin.json have different versions."); process.exit(1); }
const address = (s) => s.replace(/https:\/\/github\.com\/dev-bello\/motion-design-director\/releases\/download\/v[\d.]+\/motion-director\.tgz/g, PACKAGE);
put("README.md", address(read(root, "README.md")).replace(/(config=)eyJ[\w+/=]+/, (_, a) => a + Buffer.from(start).toString("base64")).replace(/(mcp\/install\?name=motion-director&config=)%7B[^)]+/, (_, a) => a + encodeURIComponent(start)));
if (fs.existsSync(path.join(root, "docs/index.html"))) {
  put("docs/index.html", address(read(root, "docs/index.html")));
  put("docs/llms.txt", `# Motion Director

> Free, open-source motion design skill and MCP server for any AI. One sentence in, a finished film out: idea, free pictures, data, music, sound effects, animation with real motion blur, render and quality check. Also interface motion, critique and reference analysis.

Install in agents that read skills: \`npx skills add dev-bello/motion-design-director\`. As an MCP server: \`npx -y ${PACKAGE}\`. In chats: attach the one-file version.

## Read this

- [README](${REPO}#readme): what it does, how to install it
- [The skill](https://raw.githubusercontent.com/dev-bello/motion-design-director/main/skills/motion-director/SKILL.md): the entrance for an AI
- [Everything in one file](https://raw.githubusercontent.com/dev-bello/motion-design-director/main/downloads/motion-director-any-ai.md): prompt and library

## Chapters

${parts.map((p) => `- [${title(p.text)}](https://raw.githubusercontent.com/dev-bello/motion-design-director/main/skills/motion-director/${p.file})`).join("\n")}
`);
  for (const f of ["index.html", "menu.css", "menu.js"]) put(`docs/menu/${f}`, read(root, "examples/menu", f).replace('url("InstrumentSans.ttf")', 'url("../media/instrument-sans.woff")').replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">'));
  put("docs/sitemap.xml", `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>${SITE}</loc></url>\n</urlset>\n`);
}

// ---------- the numbers people read ----------
const real = {
  principles: new Set(read(skill, "knowledge/principles.md").match(/P-\d{3}/g)).size, sounds: JSON.parse(read(skill, "kit/sounds/sounds.json")).sounds.length, moves: fs.readdirSync(path.join(skill, "kit/moves")).filter((f) => f.endsWith(".html")).length,
  chapters: fs.readdirSync(path.join(skill, "knowledge")).filter((f) => f.endsWith(".md")).length, tools: (read(root, "mcp/server.mjs").match(/^\s{2}\w+: \{\s*$|^tool\(/gm) ?? []).length,
};
const wrong = [], film = JSON.parse(read(root, "examples/readme/cues.json")).effects.length;          // the bread film has its own number of sounds
for (const file of ["README.md", "docs/index.html", "skills/motion-director/SKILL.md"]) if (fs.existsSync(path.join(root, file))) for (const [, n, what] of read(root, file).matchAll(/\b(\d+) (?:built-in |free |evidence-tagged )?(principles|sounds|moves|chapters)\b/g)) if (+n !== real[what] && !(what === "sounds" && +n === film)) wrong.push(`${file} says ${n} ${what}, there are ${real[what]}`);
console.log(old.length ? `${check ? "Out of date" : "Made"}: ${old.join(", ")}` : "Everything is up to date.");
console.log(`In the skill: ${Object.entries(real).filter(([k]) => k !== "tools").map(([k, v]) => `${v} ${k}`).join(", ")}. Zip ${(fs.statSync(path.join(root, "downloads/motion-director.zip")).size / 1e6).toFixed(1)} MB.`);
if (wrong.length) console.log("WRONG NUMBERS: " + wrong.join("; "));
if (wrong.length || (check && old.length)) process.exit(1);
