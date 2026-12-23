// Renders small pages whose right answer is known, in every format, and checks the pixels.
// Run: node --test tests/kit.test.mjs      Needs Chrome and ffmpeg. About half a minute.
import assert from "node:assert/strict";
import { execFile, spawn, spawnSync } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { after, describe, test } from "node:test";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url)), kit = path.join(here, "../skills/motion-director/kit"), pages = path.join(here, "pages");
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "kit-test-"));
after(() => fs.rmSync(tmp, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }));

const render = (...args) => new Promise((ok, bad) => execFile("node", [path.join(kit, "render.mjs"), ...args], { timeout: 90000 }, (e, so, se) => (e ? bad(new Error(se || so || e.message)) : ok(so))));
const probe = (file, what) => JSON.parse(spawnSync("ffprobe", ["-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", file], { encoding: "utf8" }).stdout)[what];
/** the raw pixels of frame n: get(x, y) gives [r, g, b, a] */
function picture(file, n = 0, w = 480) {
  const h = (w * 270) / 480, r = spawnSync("ffmpeg", ["-v", "error", "-i", file, "-vf", `select=eq(n\\,${n}),format=rgba`, "-frames:v", "1", "-f", "rawvideo", "-"], { maxBuffer: 1e9 }).stdout, W = r.length / 4 / h;
  return { r, W, h, get: (x, y) => [...r.subarray((y * W + x) * 4, (y * W + x) * 4 + 4)] };
}
const near = (a, b, by, what) => b.forEach((v, i) => assert.ok(Math.abs(a[i] - v) <= by, `${what}: got ${a}, expected ${b} within ${by}`));
const GROUND = [0x20, 0x40, 0x60], BOX = [0xff, 0x80, 0], lin = (v) => ((v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4), gam = (v) => 255 * (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055);
/** both colours, half and half, added up as light (which is brighter than the plain average) */
const HALF = GROUND.map((g, i) => gam((lin(g) + lin(BOX[i])) / 2));

describe("the kit", { concurrency: 3 }, () => {
  test("still colours come out exactly, and fast edges blur as light", async () => {
    const f = path.join(tmp, "a.png"); await render(path.join(pages, "stage.html"), f, "--at", "0.5");
    const p = picture(f); // at 0.5 s the square covers x = 180 to 260, and travels 16 px while the shutter is open
    near(p.get(400, 60), GROUND, 1, "ground"); near(p.get(220, 60), BOX, 1, "inside the square"); near(p.get(170, 60), GROUND, 1, "before the blur starts");
    near(p.get(179, 60), HALF, 9, "the middle of the leading blur"); assert.ok(p.get(174, 60)[0] < p.get(184, 60)[0], "the blur is a ramp");
  });
  test("a frame is the same whenever and however often it is asked for", async () => {
    const f = path.join(tmp, "b.png"); await render(path.join(pages, "stage.html"), f, "--at", "0.4,0.7,0.4,0.1", "--width", "480", "--cols", "4");
    const p = picture(f, 0, 480); let worst = 0; for (let y = 0; y < 270; y++) for (let x = 0; x < 480; x++) for (let k = 0; k < 3; k++) worst = Math.max(worst, Math.abs(p.r[(y * p.W + x) * 4 + k] - p.r[(y * p.W + x + 2 * 486) * 4 + k]));
    assert.equal(worst, 0);
  });
  test("slow type glides instead of trembling", async () => {
    const at = Array.from({ length: 10 }, (_, i) => (0.2 + i / 30).toFixed(4)), f = path.join(tmp, "c.png"); await render(path.join(pages, "stage.html"), f, "--at", at.join(","), "--width", "480", "--cols", "10");
    const p = picture(f), mid = at.map((_, i) => { let sum = 0, by = 0; for (let y = 150; y < 240; y++) for (let x = 120; x < 340; x++) { const v = p.r[(y * p.W + x + i * 486) * 4] - 0x20; if (v > 6) { sum += v; by += v * x; } } // 6: the kit's dither noise is not type
 return by / sum; });
    for (let i = 1; i < 10; i++) assert.ok(Math.abs(mid[i] - mid[0] - 0.1 * i) < 0.08, `after ${i} frames it moved ${(mid[i] - mid[0]).toFixed(3)} px instead of ${(0.1 * i).toFixed(1)}`);
  });
  test("mp4: right length, size, colour labels and colours, with two browsers and with sound", async () => {
    const wav = path.join(tmp, "s.wav"), f = path.join(tmp, "d.mp4"); spawnSync("ffmpeg", ["-v", "error", "-y", "-f", "lavfi", "-i", "sine=440:d=1:r=48000", wav]);
    await render(path.join(pages, "stage.html"), f, "--jobs", "2", "--audio", wav, "--samples", "4");
    const [v, a] = probe(f, "streams"); assert.deepEqual([v.nb_read_frames, v.width, v.height, v.r_frame_rate, v.pix_fmt, v.color_space, v.color_transfer, v.color_primaries, v.color_range], ["30", 480, 270, "30/1", "yuv420p", "bt709", "bt709", "bt709", "tv"]); assert.equal(a.codec_type, "audio"); assert.ok(Math.abs(probe(f, "format").duration - 1) < 0.03);
    const p = picture(f, 15); near(p.get(400, 60), GROUND, 4, "ground in the mp4"); near(p.get(220, 60), BOX, 5, "square in the mp4"); // frame 15 is made by the second browser
  });
  test("mov keeps a clear ground clear, with clean edges", async () => {
    const f = path.join(tmp, "e.mov"); await render(path.join(pages, "clear.html"), f, "--from", "0.4", "--to", "0.6", "--samples", "8");
    assert.match(probe(f, "streams")[0].pix_fmt, /^yuva444p1[02]le$/); const p = picture(f, 3); // frame 3 is t = 0.5
    assert.ok(p.get(400, 60)[3] <= 2, "the ground is clear"); near(p.get(220, 60), [...BOX, 255], 5, "the square is solid"); const edge = p.get(180, 60); assert.ok(edge[3] > 60 && edge[3] < 200, `the blur is half clear (${edge})`); near(edge, BOX, 12, "the blurred edge has no dark fringe");
  });
  test("webp and gif: every frame, right speed, for ever", async () => {
    const w = path.join(tmp, "f.webp"), g = path.join(tmp, "f.gif"); await Promise.all([render(path.join(pages, "stage.html"), w, "--fps", "25", "--samples", "2", "--width", "240"), render(path.join(pages, "stage.html"), g, "--fps", "25", "--samples", "2", "--width", "240")]);
    const b = fs.readFileSync(w); let n = 0, ms = 0; for (let i = b.indexOf("ANMF"); i > 0; i = b.indexOf("ANMF", i + 4)) { n++; ms += b.readUIntLE(i + 8 + 12, 3); } assert.ok(n >= 24 && n <= 25, `${n} frames`); assert.equal(ms, 1000); assert.equal(b.readUInt16LE(b.indexOf("ANIM") + 12), 0, "loops for ever");
    const s = probe(g, "streams")[0]; assert.equal(s.nb_read_frames, "25"); assert.ok(Math.abs(probe(g, "format").duration - 1) < 0.02);
  });
  test("pages without the stage work too, blur included", async () => {
    const f = path.join(tmp, "g.png"); await render(path.join(pages, "seek.html"), f, "--at", "0.5"); const p = picture(f);
    near(p.get(400, 60), GROUND, 1, "ground"); near(p.get(220, 60), BOX, 1, "square"); near(p.get(179, 60), HALF, 26, "blur");
  });
  test("pages without the stage, as a loop and as a film: blur does not cost frames", async () => {
    const w = path.join(tmp, "k.webp"), m = path.join(tmp, "k.mp4"), g = path.join(tmp, "k.gif"), args = ["--fps", "25", "--samples", "4", "--width", "240"], page = path.join(pages, "seek.html"); await render(page, w, ...args); await Promise.all([render(page, m, ...args), render(page, g, ...args)]);
    const b = fs.readFileSync(w); let n = 0, ms = 0; for (let i = b.indexOf("ANMF"); i > 0; i = b.indexOf("ANMF", i + 4)) { n++; ms += b.readUIntLE(i + 8 + 12, 3); } assert.ok(n >= 15 && n <= 19, `${n} different frames in the loop`); assert.equal(ms, 1000);          // the square is in the picture for 0.58 s and its blur: about 17 frames. Moments counted as frames would give 7
    for (const f of [m, g]) { assert.equal(probe(f, "streams")[0].nb_read_frames, "25"); assert.ok(Math.abs(probe(f, "format").duration - 1) < 0.011, `${path.extname(f)} lasts ${probe(f, "format").duration} s`); }
  });
  test("a browser that dies halfway costs nothing: same film, same frames", async () => {
    const calm = path.join(tmp, "calm.mov"), hurt = path.join(tmp, "hurt.mov"), args = ["--samples", "24", "--fps", "60"], own = fs.mkdtempSync(path.join(tmp, "own-"));
    await render(path.join(pages, "stage.html"), calm, ...args);
    const said = await new Promise((ok, bad) => {
      const p = spawn("node", [path.join(kit, "render.mjs"), path.join(pages, "stage.html"), hurt, ...args], { env: { ...process.env, TMPDIR: own } }); let out = "", killed = false;
      p.stdout.on("data", (d) => { out += d; if (!killed && /[2-6]0%/.test(out)) { killed = true; spawnSync("pkill", ["-9", "-f", `user-data-dir=${own}`]); } }); p.stderr.on("data", (d) => (out += d)); p.on("close", (c) => (c ? bad(new Error(out)) : ok(out)));
    });
    assert.match(said, /Carrying on in a new one/); assert.equal(probe(hurt, "streams")[0].nb_read_frames, "60");
    const sum = (f) => spawnSync("ffmpeg", ["-v", "error", "-i", f, "-f", "framemd5", "-"], { encoding: "utf8" }).stdout; assert.equal(sum(hurt), sum(calm), "every frame is identical");
  });
  test("a packed page needs no other file", async () => {
    const f = path.join(tmp, "h.html"); await render(path.join(pages, "stage.html"), f); const html = fs.readFileSync(f, "utf8"); assert.ok(!/^\s*(import|export)\s/m.test(html), "nothing left to import");
    const again = path.join(tmp, "h.png"); await render(f, again, "--at", "0.5"); near(picture(again).get(220, 60), BOX, 1, "the packed page draws the same");
    const film = path.join(tmp, "dot.html"); await render(path.join(here, "../examples/a-dot-can/film.html"), film); const big = fs.readFileSync(film, "utf8"); assert.ok(big.includes("data:font/ttf;base64,") && !/url\((?!["']?data:)/.test(big), "the font is inside");
  });
  test("the preview server only answers this page", async () => {
    const home = fs.mkdtempSync(path.join(tmp, "home-")); fs.copyFileSync(path.join(pages, "stage.html"), path.join(home, "stage.html")); fs.mkdirSync(path.join(home, ".hidden")); fs.writeFileSync(path.join(home, ".hidden", "a.txt"), "x");
    const p = spawn("node", [path.join(kit, "render.mjs"), path.join(home, "stage.html")]), url = await new Promise((ok) => p.stdout.on("data", (d) => { const m = /http:\S+/.exec(d); if (m) ok(new URL(m[0])); }));
    const ask = (at, more = {}) => new Promise((ok) => http.request({ host: "127.0.0.1", port: url.port, path: at, ...more }, (r) => { r.resume(); ok(r.statusCode); }).end());
    try {
      assert.equal(await ask(url.pathname), 200); assert.equal(await ask("/kit/motion.js"), 200);
      assert.equal(await ask(url.pathname, { headers: { host: "evil.example" } }), 403, "another site's name"); assert.equal(await ask("/../make_known.py"), 404, "outside the folder"); assert.equal(await ask("/kit/%2e%2e/SKILL.md"), 404, "outside the kit"); assert.equal(await ask("/.hidden/a.txt"), 404, "a hidden folder"); assert.equal(await ask("/__frame/x", { method: "POST" }), 404, "frames nobody asked for");
    } finally { p.kill(); }
  });
  test("charts tell the truth, and are drawn where they say", async () => {
    const f = path.join(tmp, "charts.png"); await render(path.join(pages, "charts.html"), f, "--at", "2.5"); // the page checks itself and stops if something is wrong
    const p = picture(f), run = (y, hit) => { let n = 0; for (let x = 0; x < p.W; x++) if (hit(p.get(x, y))) n++; return n; }, red = run(60, ([r, g]) => r > 240 && g < 20), grey = run(120, ([r, g, b]) => r > 60 && r < 110 && Math.abs(r - g) < 6 && Math.abs(g - b) < 6);
    assert.ok(red > 150 && Math.abs(red / grey - 2) < 0.04, `whole ${red} px, half ${grey} px`);
  });
  test("a lamp lights the side it comes from, smoothly, and nothing outside the object", async () => {
    const f = path.join(tmp, "lamp.png"); await render(path.join(pages, "lamp.html"), f, "--at", "0");
    const p = picture(f, 0, 800), row = (i) => Array.from({ length: 196 }, (_, x) => p.get(22 + 240 * i + x, 120)[0]), left = row(0), right = row(1), plain = row(2);
    assert.ok(left[6] > 130 && Math.abs(left[98] - 90) < 4 && left[189] < 25, `lit from the left: ${left[6]}, ${left[98]}, ${left[189]}`); assert.ok(right[189] > 130 && right[6] < 25, `lit from the right: ${right[6]}, ${right[189]}`);
    assert.ok(left.slice(4, 191).every((v, i) => Math.abs(v - right[195 - (i + 4)]) < 5), "both sides are mirror images"); assert.ok(plain.slice(3, 192).every((v) => Math.abs(v - 128) < 3), "no lamp, no change");
    const slow = left.map((_, i) => (i < 4 || i > 191 ? 0 : left.slice(i - 4, i + 5).reduce((x, y) => x + y) / 9)), bend = slow.slice(14, 182).map((v, i) => Math.abs(slow[i + 9] - 2 * v + slow[i + 19])); assert.ok(Math.max(...bend) < 4, `no seams: ${Math.max(...bend)}`);
    for (const x of [2, 238, 242, 478]) assert.ok(p.get(x, 120)[0] < 3, "the ground stays dark");
  });
  test("a film with cues gets its sound by itself, and can hand over the list", async () => {
    const page = path.join(pages, "charts.html"), json = path.join(tmp, "cues.json"), a = path.join(tmp, "with.mp4"), b = path.join(tmp, "without.mp4"), one = path.join(tmp, "one.html");
    fs.writeFileSync(json, JSON.stringify({ music: { file: "mine.mp3" }, effects: [] }));
    const [said] = await Promise.all([render(page, json), render(page, a, "--draft"), render(page, b, "--draft", "--silent")]); assert.match(said, /4 effects, music/);
    const list = JSON.parse(fs.readFileSync(json)); assert.equal(list.seconds, 3); assert.equal(list.effects[0].file, "tap-*"); assert.equal(list.music.file, "mine.mp3", "what someone added by hand stays");
    assert.deepEqual(probe(a, "streams").map((x) => x.codec_type), ["video", "audio"]); assert.deepEqual(probe(b, "streams").map((x) => x.codec_type), ["video"]);
    const raw = spawnSync("ffmpeg", ["-v", "error", "-i", a, "-ac", "1", "-ar", "1000", "-f", "f32le", "-"], { maxBuffer: 1e9 }).stdout, x = new Float32Array(raw.buffer.slice(raw.byteOffset, raw.byteOffset + (raw.length & ~3))), loud = (t0, t1) => Math.max(...x.slice(t0 * 1000, t1 * 1000).map(Math.abs)); assert.ok(loud(0.47, 0.6) > 20 * loud(0.1, 0.4), `the tap is heard at its time (${loud(0.47, 0.6)}, before it ${loud(0.1, 0.4)})`);
    await render(page, one); const html = fs.readFileSync(one, "utf8"); assert.match(html, /window\.filmSound = "data:audio\/mpeg;base64,/); assert.ok(!/^\s*import\s/m.test(html), "nothing is left to load");
  });
});
