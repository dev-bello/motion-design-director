#!/usr/bin/env node
// render.mjs: turns a page into a film. Needs Node 22 or newer, ffmpeg, and Chrome (or Edge, Brave, Chromium).
//
//   node render.mjs film.html                   preview: prints an address to open in your browser
//   node render.mjs film.html out.mp4           the finished film (.mp4 .mov .webp .gif, by the name you give)
//   node render.mjs film.html sheet.jpg --at 0.5,1.2,3      single moments on one sheet (without --at: twelve, evenly)
//   node render.mjs film.html share.html        one page with everything inside it, to double-click or send
//   node render.mjs film.html cues.json         the film's sound list, for mix.py
//
// A film with cues gets its sound by itself: they are mixed first (kit/mix.py, needs Python 3).
//
//   --draft             fast rough version       --audio mix.wav   use this sound instead (or --silent)
//   --from 2 --to 5     only that stretch        --samples 32      moments per frame for motion blur (1 = none)
//   --width 960         smaller output           --fps 30          other frame rate
//   --jobs 2            two browsers at once     --quality 16      mp4: lower is better. webp: higher is better
//   --cols 4            columns on the sheet     --root dir        folder the page may load files from
//
// The page either uses stage.js, or sets window.film = { width, height, fps, seconds, seek(t) } itself. seek(t)
// must paint time t completely (any HTML, SVG or canvas). The page can import the kit from "/kit/stage.js".
import { spawn, spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const KIT = path.dirname(fileURLToPath(import.meta.url));
const TYPES = {
  html: "text/html; charset=utf-8", js: "text/javascript", mjs: "text/javascript", css: "text/css", json: "application/json",
  svg: "image/svg+xml", png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", webp: "image/webp", gif: "image/gif",
  woff2: "font/woff2", woff: "font/woff", ttf: "font/ttf", otf: "font/otf",
  wav: "audio/wav", mp3: "audio/mpeg", m4a: "audio/mp4", flac: "audio/flac", mp4: "video/mp4", webm: "video/webm", csv: "text/csv",
};
const typeOf = (file) => TYPES[path.extname(file).slice(1).toLowerCase()] ?? "application/octet-stream";
const stop = (message) => { console.error(message); process.exit(1); };
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const even = (x) => Math.max(2, Math.round(x / 2) * 2);

// ---------- what was asked ----------
const opt = {}, names = [];
for (let args = process.argv.slice(2), i = 0; i < args.length; i++) {
  if (!args[i].startsWith("--")) names.push(args[i]);
  else if (["--draft", "--help", "--silent"].includes(args[i])) opt[args[i].slice(2)] = true;
  else opt[args[i].slice(2)] = args[++i];
}
const num = (name, otherwise) => {
  if (!(name in opt)) return otherwise;
  const v = Number(opt[name]);
  return Number.isFinite(v) ? v : stop(`--${name} needs a number`);
};
if (!names.length || opt.help) {
  const lines = fs.readFileSync(fileURLToPath(import.meta.url), "utf8").split("\n").slice(1);
  console.log(lines.slice(0, lines.findIndex((l) => !l.startsWith("//"))).map((l) => l.replace(/^\/\/ ?/, "")).join("\n"));
  process.exit(0);
}
const page = path.resolve(names[0]), out = names[1] && path.resolve(names[1]), ext = out ? path.extname(out).toLowerCase() : "";
if (!fs.existsSync(page)) stop(`No such page: ${page}`);
if (out === page) stop("That would overwrite the page itself. Give the result another name.");

if (typeof WebSocket === "undefined") stop(`This needs Node 22 or newer. You have ${process.version}.`);
const root = fs.realpathSync(path.resolve(opt.root ?? path.dirname(page)));
if (path.relative(root, fs.realpathSync(page)).startsWith("..")) stop("The page must be inside --root");

const running = [];            // browsers to close if this is stopped early
const inbox = new Map();       // finished frames arrive here
class Lost extends Error {}    // the browser went away (closed, crashed, or the computer slept): carry on in a new one
const key = randomBytes(12).toString("hex");
const server = http.createServer(serve);
await new Promise((ok) => server.listen(num("port", 0), "127.0.0.1", ok));
const base = `http://127.0.0.1:${server.address().port}`;
const address = `${base}/${path.relative(root, fs.realpathSync(page)).split(path.sep).map(encodeURIComponent).join("/")}`;

if (out) {
  await render().then(console.log, (e) => { console.error(String(e?.message ?? e)); process.exitCode = 1; });
  server.close();
} else {
  console.log(`Open ${address}\nSpace plays, arrows step one frame, B shows motion blur, G shows safe areas. Ctrl+C here stops it.`);
}

// ---------- a small file server that only this computer can reach ----------
function serve(q, r) {
  const no = (code) => r.writeHead(code).end();
  if (q.headers.host !== base.slice(7)) return no(403);        // another site cannot talk to it through your browser
  const url = new URL(q.url, base), name = decodeURIComponent(url.pathname);
  if (q.method === "POST") {
    const take = inbox.get(name), parts = [];
    if (!take || url.searchParams.get("key") !== key) return no(404);
    q.on("data", (d) => parts.push(d));
    q.on("end", async () => { try { await take(Buffer.concat(parts), Number(url.searchParams.get("n"))); r.writeHead(204).end(); } catch { no(500); } });
    return;
  }
  const inKit = name.startsWith("/kit/"), dir = inKit ? KIT : root;
  let file;
  try { file = fs.realpathSync(path.join(dir, inKit ? name.slice(5) : name)); } catch { return no(404); }
  const inside = path.relative(fs.realpathSync(dir), file).split(path.sep);
  if (inside.some((part) => part.startsWith(".")) || !fs.statSync(file).isFile()) return no(404);     // nothing outside (".."), nothing hidden
  r.writeHead(200, { "content-type": typeOf(file), "cache-control": "no-store" });
  fs.createReadStream(file).pipe(r);
}

// ---------- the browser ----------
function findBrowser() {
  const mac = ["Google Chrome", "Chromium", "Microsoft Edge", "Brave Browser"].map((n) => `/Applications/${n}.app/Contents/MacOS/${n}`);
  const linux = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"].map((n) => `/usr/bin/${n}`);
  const windows = ["PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"].filter((k) => process.env[k])
    .flatMap((k) => ["Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe"].map((f) => path.join(process.env[k], f)));
  const found = [process.env.CHROME_PATH, ...mac, ...linux, ...windows].find((f) => f && fs.existsSync(f));
  return found ?? stop("No Chrome, Chromium, Edge or Brave found. Install one, or set CHROME_PATH to its program file.");
}

async function openPage(tmp) {
  const dir = fs.mkdtempSync(path.join(tmp, "b-")), portFile = path.join(dir, "DevToolsActivePort");
  const program = spawn(findBrowser(), [
    "--headless=new", "--remote-debugging-port=0", `--user-data-dir=${dir}`, "--no-first-run", "--no-default-browser-check",
    "--hide-scrollbars", "--mute-audio", "--force-color-profile=srgb", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader",
    "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-extensions",
    "--default-tile-width=1024", "--default-tile-height=1024",      // small tiles make tilted pages soft
    ...(process.platform === "darwin" ? ["--use-angle=metal"] : []), "about:blank",
  ], { stdio: "ignore" });
  running.push(program);
  for (let i = 0; i < 150 && !fs.existsSync(portFile); i++) await wait(100);
  await wait(100);
  if (!fs.existsSync(portFile)) { program.kill(); throw new Error("The browser did not start."); }
  const port = fs.readFileSync(portFile, "utf8").split("\n")[0];
  const tab = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((x) => x.type === "page");
  const ws = new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise((ok) => (ws.onopen = ok));

  const asked = new Map(), said = new Set();
  let id = 0, gone = false;
  const lost = () => { gone = true; for (const [, bad] of asked.values()) bad(new Lost("The browser went away.")); asked.clear(); };
  ws.onclose = lost;
  program.once("exit", lost);
  ws.onmessage = (m) => {
    const d = JSON.parse(m.data), p = d.params;
    if (d.id) {
      const [ok, bad] = asked.get(d.id);
      asked.delete(d.id);
      return d.error ? bad(new Error(d.error.message)) : ok(d.result);
    }
    if (d.method === "Runtime.exceptionThrown") said.add(p.exceptionDetails.exception?.description ?? p.exceptionDetails.text);
    if (d.method === "Runtime.consoleAPICalled" && p.type === "error") said.add(p.args.map((a) => a.value ?? a.description ?? "").join(" "));
    if (d.method === "Log.entryAdded" && p.entry.level === "error" && !p.entry.url?.endsWith("favicon.ico")) said.add(`${p.entry.text} ${p.entry.url ?? ""}`);
  };
  const send = (method, params = {}) => new Promise((ok, bad) => { if (gone) return bad(new Lost("The browser went away.")); asked.set(++id, [ok, bad]); ws.send(JSON.stringify({ id, method, params })); });
  const run = async (expression) => {
    const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error("The page stopped: " + (r.exceptionDetails.exception?.description ?? r.exceptionDetails.text));
    return r.result.value;
  };
  const size = (width, height) => send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: false });

  for (const part of ["Runtime", "Log", "Page"]) await send(`${part}.enable`);
  await size(1920, 1080);
  await send("Page.navigate", { url: address + "?render" });
  for (let t0 = Date.now(); !(await run("!!window.film").catch(() => false)); await wait(80)) {
    if (Date.now() - t0 > 15000) throw new Error("The page never set window.film.\n" + [...said].join("\n"));
  }
  const info = await run(`(async () => {
    const f = window.film; await f.ready; await document.fonts.ready;
    return { w: f.width, h: f.height, fps: f.fps, seconds: f.seconds, samples: f.samples ?? 1, stage: !!f.pixels, clear: !!f.clear, cues: f.cues ?? null };
  })()`);
  if (!info.stage) await size(info.w, info.h);
  const close = () => { ws.close(); program.kill(); return new Promise((ok) => { program.once("exit", ok); setTimeout(ok, 3000); }); };
  return { info, run, send, said, close, lost };
}

// ---------- ffmpeg ----------
function ffmpeg(args) {
  const p = spawn("ffmpeg", ["-v", "error", "-y", ...args], { stdio: ["pipe", "inherit", "pipe"] });
  let err = "", over = false;
  p.on("error", () => { err = "not found. Install it first (Mac: brew install ffmpeg)."; });
  p.stderr.on("data", (d) => (err += d));
  p.stdin.on("error", () => {});
  const closed = new Promise((ok) => p.on("close", (code) => { over = true; ok(code); }));
  return {
    write: (bytes) => (over ? Promise.resolve() : new Promise((ok) => { if (p.stdin.write(bytes)) return ok(); p.stdin.once("drain", ok); closed.then(ok); })),
    end: async () => { p.stdin.end(); if (await closed) throw new Error("ffmpeg: " + err.slice(-600)); },
  };
}
function has(program, args, word) {
  const r = spawnSync(program, args, { encoding: "utf8" });
  return !r.error && (!word || `${r.stdout}${r.stderr}`.includes(word));
}

// ---------- rendering ----------
async function render() {
  // a Mac that falls asleep stops the render halfway, so keep it awake until this program ends
  if (process.platform === "darwin") spawn("caffeinate", ["-i", "-w", String(process.pid)], { stdio: "ignore" }).on("error", () => {}).unref();
  const t0 = Date.now(), tmp = fs.mkdtempSync(path.join(os.tmpdir(), "film-")), open = [];
  const clean = () => fs.rmSync(tmp, { recursive: true, force: true, maxRetries: 6, retryDelay: 200 });
  for (const signal of ["SIGINT", "SIGTERM"]) process.once(signal, () => { running.forEach((p) => p.kill()); clean(); process.exit(130); });
  fs.mkdirSync(path.dirname(out), { recursive: true });
  try {
    const first = await openPage(tmp);
    open.push(first);
    const { w, h, stage, clear, seconds } = first.info;
    const fps = num("fps", opt.draft ? Math.min(30, first.info.fps) : first.info.fps);
    const n = Math.max(1, Math.round(num("samples", opt.draft ? 1 : first.info.samples)));
    const wide = even(num("width", opt.draft && !opt.at && ![".jpg", ".jpeg", ".png"].includes(ext) ? w / 2 : w)), tall = even((wide * h) / w);
    const scale = wide === w ? "" : `scale=${wide}:${tall}:flags=lanczos,`;

    // Pages on the stage send finished frames. Other pages send PNG pictures of every moment, and ffmpeg adds them up as light.
    const light = (power) => ["r", "g", "b"].map((c) => `${c}='pow(val/maxval,${power})*maxval'`).join(":");
    const input = stage
      ? ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${w}x${h}`, "-r", String(fps), "-i", "-"]
      : ["-f", "image2pipe", "-c:v", "png", "-r", String(fps * n), "-i", "-"];
    const average = stage || n === 1 ? ""
      : `format=gbrp16le,lutrgb=${light(2.2)},tmix=frames=${n},select='not(mod(n+1\\,${n}))',setpts=N/${fps}/TB,fps=${fps},lutrgb=${light(1 / 2.2)},`;                    // fps: without it ffmpeg still counts moments as frames, and a loop would show only its beginning

    if (ext === ".json") {
      if (!first.info.cues) throw new Error("This film has no cues. Give film({ cues: [{ at: 1.2, file: \"land-soft-*\" }] }) first.");
      const old = fs.existsSync(out) ? JSON.parse(fs.readFileSync(out, "utf8")) : {}, all = { ...old, ...cueList(first.info, path.dirname(out) === path.dirname(page)) };
      fs.writeFileSync(out, JSON.stringify(all, null, 1));
      return `${out}: ${all.effects?.length ?? 0} effects${all.music ? ", music" : ""}${all.voice?.length ? ", voice" : ""}. Now: python3 ${path.join(KIT, "mix.py")} ${out} mix.wav`;
    }
    if (ext === ".html") {                                  // the sound goes in as well, small enough to send
      const wav = opt.audio ?? (first.info.cues && !opt.silent ? mixed(first.info) : null), mp3 = path.join(tmp, "sound.mp3");
      if (wav) await ffmpeg(["-i", path.resolve(wav), "-b:a", "160k", mp3]).end();
      complain();
      return pack(wav && `data:audio/mpeg;base64,${fs.readFileSync(mp3).toString("base64")}`);
    }
    if ([".jpg", ".jpeg", ".png"].includes(ext)) opt.at ??= Array.from({ length: 12 }, (_, i) => ((i / 11) * (seconds - 1 / fps)).toFixed(2)).join(",");      // no times given: twelve, from the first frame to the last
    if (opt.at) return await sheet(first);
    return await movie();

    /** What mix.py needs. Files that lie next to the page get their full address, names of kit sounds stay as they are. */
    function cueList({ cues, seconds }, near) {
      const full = (e) => ({ ...e, file: near || !/\.\w+$/.test(e.file) ? e.file : path.resolve(path.dirname(page), e.file) });
      return { seconds, ...cues, ...(cues.effects && { effects: cues.effects.map(full) }), ...(cues.voice && { voice: cues.voice.map(full) }), ...(cues.music && { music: full(cues.music) }) };
    }
    function mixed(info) {
      const list = path.join(tmp, "cues.json"), wav = path.join(tmp, "mix.wav");
      fs.writeFileSync(list, JSON.stringify(cueList(info)));
      const r = spawnSync(process.platform === "win32" ? "python" : "python3", [path.join(KIT, "mix.py"), list, wav], { encoding: "utf8" });
      if (r.error || r.status) throw new Error(`The sound could not be mixed: ${(r.error?.message ?? r.stderr ?? "").trim()}\nAdd --silent to render without it.`);
      console.log(r.stdout.split("\n").filter((l) => /^(voice|note)|LUFS/.test(l)).map((l) => l.replace(wav, "sound")).join("\n"));
      return wav;
    }

    /** Paints the moments `times` in one browser and hands each finished frame to `sink`, in order. If the browser goes away, a new one carries on. */
    async function shoot(b, times, sink, tell) {
      let got = 0, tries = 0, watch;
      const take = async (bytes) => { await sink(bytes); got++; tell?.(got); watch?.refresh(); };
      while (got < times.length) {
        const before = got;
        watch = setTimeout(() => b.lost(), 180000);        // three minutes without a frame: it is not coming
        try { await (stage ? fromStage(b, times, got, take) : fromScreen(b, times, got, take)); } catch (e) {
          if (!(e instanceof Lost) || (tries = got > before ? 1 : tries + 1) > 3) throw e;
          console.log(`The browser went away at frame ${got} of ${times.length}. Carrying on in a new one.`);
          await b.close();
          Object.assign(b, await openPage(tmp));
        } finally { clearTimeout(watch); }
      }
    }
    async function fromStage(b, times, start, take) {
      const name = "/__frame/" + randomBytes(4).toString("hex");
      let next = start;                                     // a frame that is sent twice counts once
      inbox.set(name, async (bytes, n) => { if (n === next) { next++; await take(bytes); } });
      try {
        await b.run(`(async () => {
          const times = ${JSON.stringify(times)}, rest = (ms) => new Promise((ok) => setTimeout(ok, ms));
          const post = async (n, body) => {
            for (let i = 0; ; i++) {
              const r = await fetch("${name}?key=${key}&n=" + n, { method: "POST", body }).catch(() => null);
              if (r?.ok) return;
              if (r || i > 20) throw new Error("A finished frame could not be handed over.");
              await rest(500);
            }
          };
          let sent = Promise.resolve();
          for (let n = ${start}; n < times.length; n++) {
            const { bytes } = window.film.pixels(times[n], ${n}, ${fps});
            await sent;
            sent = post(n, bytes);
          }
          await sent;
        })()`);
      } finally { inbox.delete(name); }
    }
    async function fromScreen(b, times, start, take) {
      for (let i = start; i < times.length; i++) {
        const moments = [];
        for (let k = 0; k < n; k++) {
          await b.run(`Promise.resolve(window.film.seek(${times[i] + (n > 1 ? (0.5 / fps) * ((k + 0.5) / n - 0.5) : 0)})).then(() => 0)`);
          moments.push(Buffer.from((await b.send("Page.captureScreenshot", { format: "png", optimizeForSpeed: true })).data, "base64"));
        }
        await take(Buffer.concat(moments));
      }
    }

    async function sheet(b) {
      const times = String(opt.at).split(",").map(Number);
      if (times.some((x) => !Number.isFinite(x))) stop("--at needs times in seconds, like 0.5,1.2,3");
      const many = times.length > 1, cols = Math.min(times.length, num("cols", h > w ? 6 : 3)), rows = Math.ceil(times.length / cols);
      const tw = many ? even(num("width", h > w ? 300 : 640)) : wide, th = even((tw * h) / w);
      const tile = many ? `,tile=${cols}x${rows}:padding=6:color=0x303036` : "";
      const f = ffmpeg([...input, "-vf", `${average}scale=${tw}:${th}:flags=lanczos${tile}`, "-frames:v", "1", "-update", "1", ...(ext === ".png" ? [] : ["-q:v", "2"]), out]);
      await shoot(b, times, f.write);
      await f.end();
      complain();
      return `${out}: ${times.length} moment${many ? `s, ${cols} across, read left to right: ${times.join(", ")} s` : ""}`;
    }

    async function movie() {
      if (![".mp4", ".mov", ".webp", ".gif"].includes(ext)) stop("Name the film .mp4, .mov, .webp or .gif, or a picture .jpg or .png.");
      const from = num("from", 0), to = Math.min(num("to", seconds), seconds), total = Math.round((to - from) * fps);
      if (total < 1) stop("Nothing to render between --from and --to.");
      const jobs = Math.max(1, Math.min(num("jobs", 1), 4, total)), parts = jobs > 1 || ext === ".webp" || ext === ".gif";

      const tags = "-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv".split(" ");
      const to709 = `${scale}scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv`;
      const finish = ext === ".mov"
        ? ["-c:v", "prores_ks", "-profile:v", clear ? "4444" : "3", "-pix_fmt", clear ? "yuva444p10le" : "yuv422p10le", ...tags]
        : ["-c:v", "libx264", "-preset", opt.draft ? "veryfast" : "slow", "-crf", String(num("quality", opt.draft ? 20 : 16)), "-pix_fmt", "yuv420p", ...tags, "-movflags", "+faststart"];
      if (first.info.cues && !opt.audio && !opt.silent && [".mp4", ".mov"].includes(ext)) opt.audio = mixed(first.info);
      const sound = opt.audio ? ["-ss", String(from), "-i", path.resolve(opt.audio), "-map", "0:v", "-map", "1:a", "-c:a", ext === ".mov" ? "pcm_s16le" : "aac", ...(ext === ".mov" ? [] : ["-b:a", "256k"]), "-t", String(total / fps)] : [];

      const times = Array.from({ length: total }, (_, i) => +(from + i / fps).toFixed(6)), done = Array(jobs).fill(0), files = [];
      let said = 0;
      const tell = (job) => (count) => {
        done[job] = count;
        const tenth = Math.floor((done.reduce((x, y) => x + y) / total) * 10);
        if (tenth > said) { said = tenth; console.log(`${tenth * 10}%  ${((Date.now() - t0) / 1000).toFixed(0)} s`); }
      };
      await Promise.all(done.map(async (_, job) => {
        const b = job ? await openPage(tmp) : first;
        if (job) open.push(b);
        const mine = times.slice(Math.floor((total * job) / jobs), Math.floor((total * (job + 1)) / jobs));
        files[job] = parts ? path.join(tmp, `part${job}.mkv`) : out;
        const f = ffmpeg(parts
          ? [...input, "-vf", `${average}format=${clear ? "bgra" : "bgr0"}`, "-c:v", "ffv1", "-level", "3", "-threads", "4", files[job]]
          : [...input, ...sound, "-vf", `${average}${to709},format=${finish[finish.indexOf("-pix_fmt") + 1]}`, ...finish, files[job]]);
        await shoot(b, mine, f.write, tell(job));
        await f.end();
      }));

      if (parts) {
        const list = path.join(tmp, "list.txt");
        fs.writeFileSync(list, files.map((f) => `file '${f}'`).join("\n"));
        const all = ["-f", "concat", "-safe", "0", "-i", list];
        if (ext === ".webp") await webp(all, total);
        else if (ext === ".gif") await ffmpeg([...all, "-vf", `${scale}split[a][b];[a]palettegen=max_colors=${num("colors", 128)}:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle`, "-loop", "0", out]).end();
        else await ffmpeg([...all, ...sound, "-vf", to709, ...finish, out]).end();
      }
      complain();
      return `${out}: ${total} frames, ${(total / fps).toFixed(2)} s, ${(fs.statSync(out).size / 1e6).toFixed(1)} MB, made in ${((Date.now() - t0) / 1000).toFixed(0)} s`;
    }

    async function webp(all, total) {
      const quality = String(num("quality", 80));
      if (has("ffmpeg", ["-hide_banner", "-encoders"], "libwebp_anim")) {
        return ffmpeg([...all, "-vf", `${scale}format=${clear ? "yuva420p" : "yuv420p"}`, "-c:v", "libwebp_anim", "-quality", quality, "-compression_level", "5", "-loop", "0", "-an", out]).end();
      }
      if (!has("img2webp", ["-version"])) throw new Error("This ffmpeg cannot write moving WebP. Install Google's WebP tools (Mac: brew install webp), or ask for .gif.");
      await ffmpeg([...all, "-vf", `${scale}format=${clear ? "rgba" : "rgb24"}`, path.join(tmp, "w%05d.png")]).end();
      const args = ["-loop", "0"];
      for (let i = 0; i < total; i++) args.push("-lossy", "-q", quality, "-m", "4", "-d", String(Math.round(((i + 1) * 1000) / fps) - Math.round((i * 1000) / fps)), path.join(tmp, `w${String(i + 1).padStart(5, "0")}.png`));
      const code = await new Promise((ok) => spawn("img2webp", [...args, "-o", out], { stdio: ["ignore", "ignore", "ignore"] }).on("close", ok));
      if (code) throw new Error("img2webp could not write the file.");
    }

    function complain() { for (const b of open) if (b.said.size) console.log("The page complained:\n" + [...b.said].slice(0, 5).join("\n")); }
  } finally {
    await Promise.all(open.map((b) => b.close()));
    clean();
  }
}

// ---------- one page with everything inside it ----------
/** Puts the kit, the film's own scripts, and its fonts, pictures and sounds into one HTML file that needs nothing else. */
function pack(sound) {
  const home = path.dirname(page), made = new Map(), order = [];
  const asData = (file) => `data:${typeOf(file).split(";")[0]};base64,${fs.readFileSync(file).toString("base64")}`;
  const find = (from, name) => (name.startsWith("/kit/") ? path.join(KIT, name.slice(5)) : path.resolve(from, name));
  // files named in quotes or in url(...) are put in place of their names
  const inline = (code, from) => code.replace(/(["'`(])((?:\.\/|\.\.\/)?[\w\-./ ]+\.(?:ttf|otf|woff2?|png|jpe?g|webp|gif|svg|mp3|wav|m4a|flac|mp4|webm|json|csv))(["'`)])/gi, (all, a, name, b) => {
    const file = find(from, name);
    return fs.existsSync(file) ? `${a}${asData(file)}${b}` : all;
  });
  const imports = (code, from) => code.replace(/^\s*import\s*\{([^}]*)\}\s*from\s*["']([^"']+)["'];?/gm, (_, list, name) => `const {${list.replace(/\s+as\s+/g, ": ")}} = ${module_(find(from, name))};`);
  function module_(file) {
    if (!made.has(file)) {
      const name = `__${path.basename(file).replace(/\W/g, "_")}_${made.size}`;
      made.set(file, name);
      const code = fs.readFileSync(file, "utf8"), shared = [...code.matchAll(/^export\s+(?:async\s+)?(?:const|let|function\*?|class)\s+([\w$]+)/gm)].map((m) => m[1]);
      const body = inline(imports(code, path.dirname(file)), path.dirname(file)).replace(/^export\s+(?=(?:async\s+)?(?:const|let|function|class)\s)/gm, "");
      order.push(`const ${name} = (() => {\n${body}\nreturn { ${shared.join(", ")} };\n})();`);
    }
    return made.get(file);
  }
  let html = fs.readFileSync(page, "utf8");
  html = html.replace(/<script\s+type="module"(?:\s+src="([^"]+)")?\s*>([\s\S]*?)<\/script>/g, (_, src, code) => {
    const from = src ? path.dirname(find(home, src)) : home, own = imports(src ? fs.readFileSync(find(home, src), "utf8") : code, from), before = order.splice(0).join("\n");
    return `<script type="module">\n${before}\n${inline(own, from)}\n</script>`.replace(/<\/script(?!>$)/g, "<\\/script");
  });
  html = html.replace(/(<style[\s\S]*?<\/style>|<(?:img|audio|video|source|link)\b[^>]*>)/g, (part) => inline(part, home));
  if (sound) html = html.replace(/<script\s+type="module"/, (tag) => `<script>window.filmSound = "${sound}";</script>\n${tag}`);
  fs.writeFileSync(out, html);
  return `${out}: one page, ${(fs.statSync(out).size / 1e6).toFixed(1)} MB. Double-click it to play. It needs no internet and no other file.`;
}
