// Talks to the MCP server the way AI programs do, old and new.   node --test tests/mcp.test.mjs
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { after, test } from "node:test";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url)), server = path.join(here, "..", "mcp", "server.mjs");
const base = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), "mcp-"))), work = path.join(base, "work"); fs.mkdirSync(work);
fs.writeFileSync(path.join(base, "secret.txt"), "outside"); fs.writeFileSync(path.join(work, ".env"), "KEY=1"); fs.mkdirSync(path.join(work, ".git")); fs.writeFileSync(path.join(work, ".git", "config.txt"), "x");
fs.symlinkSync(path.join(base, "secret.txt"), path.join(work, "link.txt")); fs.symlinkSync(path.join(base, "not-yet.txt"), path.join(work, "dangling.txt")); fs.symlinkSync(base, path.join(work, "up"));
const META = { "io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientInfo": { name: "test", version: "1" }, "io.modelcontextprotocol/clientCapabilities": {} };

function connect(modern) {
  const p = spawn("node", [server, "--folder", work], { stdio: ["pipe", "pipe", "inherit"] }), waiting = new Map(), notes = []; let id = 0, rest = "";
  p.stdout.on("data", (d) => { rest += d; const lines = rest.split("\n"); rest = lines.pop(); for (const l of lines) { const m = JSON.parse(l); assert.equal(m.jsonrpc, "2.0"); m.id === undefined ? notes.push(m) : waiting.get(m.id)?.(m); } });
  const ask = (method, params = {}, meta) => new Promise((ok) => { waiting.set(++id, ok); p.stdin.write(JSON.stringify({ jsonrpc: "2.0", id, method, params: modern ? { ...params, _meta: { ...META, ...meta } } : meta ? { ...params, _meta: meta } : params }) + "\n"); });
  return { p, notes, ask, id: () => id, tell: (method, params) => p.stdin.write(JSON.stringify({ jsonrpc: "2.0", method, params }) + "\n"), raw: (l) => p.stdin.write(l + "\n"), use: async (name, args, meta) => (await ask("tools/call", { name, arguments: args }, meta)).result, end: () => new Promise((ok) => { p.on("close", ok); p.stdin.end(); }) };
}
const said = (r) => r.content.filter((c) => c.type === "text").map((c) => c.text).join("\n"), seen = (r) => r.content.filter((c) => c.type === "image"), old = connect(false), now = connect(true);
after(async () => { await Promise.all([old.end(), now.end()]); fs.rmSync(base, { recursive: true, force: true }); });

test("older programs: handshake, then lists", async () => {
  const r = (await old.ask("initialize", { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "t", version: "1" } })).result; old.tell("notifications/initialized");
  assert.equal(r.protocolVersion, "2025-06-18"); assert.equal(r.serverInfo.name, "motion-director"); assert.ok(r.capabilities.tools && r.instructions.length > 100);
  assert.equal((await old.ask("initialize", { protocolVersion: "1999-01-01", capabilities: {} })).result.protocolVersion, "2025-11-25", "an unknown version gets the newest of its kind");
  assert.deepEqual((await old.ask("ping")).result, {}); const list = (await old.ask("tools/list")).result; assert.equal(list.resultType, undefined); assert.ok(list.tools.length >= 12);
  for (const t of list.tools) { assert.match(t.name, /^[a-z_]{3,40}$/); assert.ok(t.description.length > 60 && t.description.length < 1024, t.name); assert.equal(t.inputSchema.type, "object"); assert.ok(!("do" in t)); for (const k of t.inputSchema.required ?? []) assert.ok(t.inputSchema.properties[k], `${t.name}.${k}`); }
  assert.equal((await old.ask("resources/read", { uri: "motion-director://library/nothing" })).error.code, -32002);
});
test("newer programs: no handshake, every request stands alone", async () => {
  const d = (await now.ask("server/discover")).result; assert.equal(d.resultType, "complete"); assert.ok(d.supportedVersions.includes("2026-07-28")); assert.equal(d._meta["io.modelcontextprotocol/serverInfo"].name, "motion-director"); assert.ok(d.ttlMs > 0 && d.cacheScope === "public");
  const list = (await now.ask("tools/list")).result; assert.equal(list.resultType, "complete"); assert.ok(list.ttlMs > 0); assert.deepEqual(list.tools, (await old.ask("tools/list")).result.tools);
  const bad = (await now.ask("tools/list", {}, { "io.modelcontextprotocol/protocolVersion": "1900-01-01" })).error; assert.equal(bad.code, -32022); assert.ok(bad.data.supported.includes("2026-07-28")); assert.equal(bad.data.requested, "1900-01-01");
  assert.equal((await now.ask("tools/list", {}, { "io.modelcontextprotocol/clientCapabilities": undefined })).error.code, -32602); assert.equal((await now.ask("ping")).error.code, -32601); assert.equal((await now.ask("resources/read", { uri: "x" })).error.code, -32602);
  assert.equal((await now.ask("tools/call", { name: "nothing", arguments: {} })).error.code, -32602); assert.equal((await now.ask("no/such")).error.code, -32601);
});
test("noise does not kill it", async () => { now.raw("{ this is not json"); now.raw("[]"); now.raw("42"); now.raw('{"jsonrpc":"2.0","method":"notifications/unknown"}'); assert.ok((await now.ask("server/discover")).result); });
test("the library can be read, by every door", async () => {
  const { tools } = (await now.ask("tools/list")).result, all = /Chapters: ([^.]+)\. Workflows: ([^.]+)\./.exec(tools.find((t) => t.name === "read_chapter").description), names = `${all[1]}, ${all[2]}, kit, sounds, template, become, L01, 01-33`.split(", ");
  for (const n of names) { const r = await now.use("read_chapter", { names: [n] }); assert.ok(!r.isError && said(r).length > 300, n); }
  assert.match(said(await now.use("read_chapter", { names: ["../../../package"] })), /no chapter/); assert.match(said(await now.use("read_chapter", { names: ["knowledge/taste.md"] })), /^# Taste/);
  const { resources } = (await now.ask("resources/list")).result; for (const r of resources) assert.ok((await now.ask("resources/read", { uri: r.uri })).result.contents[0].text.length > 300, r.uri);
  for (const kind of ["film", "interface", "critique", "reference"]) { const r = await now.use("direct", { brief: "a film about my bakery", kind }); assert.ok(!r.isError && said(r).includes("a film about my bakery") && said(r).includes(work), kind); assert.ok(!/^---$/m.test(said(r).slice(0, 200))); }
  const p = (await now.ask("prompts/get", { name: "film", arguments: { brief: "my bakery" } })).result; assert.match(p.messages[0].content.text, /my bakery/); assert.equal((await now.ask("prompts/get", { name: "film" })).error.code, -32602);
});
test("wrong use is explained, not punished", async () => {
  const r = await now.use("start_film", { form: "template" }); assert.ok(r.isError); assert.match(said(r), /Missing: from.*Unknown: form.*It takes: from, file/); assert.match(said(await now.use("render", { page: 3 })), /page must be string/);
});
test("nothing outside the work folder can be read or written, nothing hidden either", async () => {
  for (const f of ["../secret.txt", path.join(base, "secret.txt"), "link.txt", "up/secret.txt", ".env", ".git/config.txt", "a/../../secret.txt"]) { const r = await now.use("read_page", { file: f }); assert.ok(r.isError && !said(r).includes("outside\n") && said(r) !== "outside", f); }
  for (const f of ["../new.html", "up/new.html", ".hidden/new.html", "dangling.txt", "link.txt", "run.sh", "x.py"]) assert.ok((await now.use("write_page", { file: f, text: "x", replace: true })).isError, f);
  assert.equal(fs.readFileSync(path.join(base, "secret.txt"), "utf8"), "outside"); assert.ok(!fs.existsSync(path.join(base, "new.html")) && !fs.existsSync(path.join(base, "not-yet.txt")));
  assert.ok((await now.use("describe_sound", { files: ["../secret.txt"] })).isError); assert.ok((await now.use("render", { page: "up/x.html", file: "a.mp4" })).isError); const all = await now.use("read_page", {}); assert.ok(!all.isError && !/\.env|link|up/.test(said(all).split("\n").slice(1).join()), said(all));
});
test("a page is written, changed in places, and never lost by accident", async () => {
  assert.ok(!(await now.use("write_page", { file: "notes/score.md", text: "one two two" })).isError); assert.ok((await now.use("write_page", { file: "notes/score.md", text: "gone" })).isError);
  assert.match(said(await now.use("write_page", { file: "notes/score.md", edits: [{ old: "one", new: "1" }, { old: "two", new: "2" }] })), /occurs 2 times/); assert.equal(said(await now.use("read_page", { file: "notes/score.md" })), "one two two", "all or nothing");
  await now.use("write_page", { file: "notes/score.md", edits: [{ old: "one", new: "$& $1" }] }); assert.equal(said(await now.use("read_page", { file: "notes/score.md" })), "$& $1 two two");
});
test("a sound is described", async () => { const r = await now.use("describe_sound", { files: ["kit:land-logo", "kit:tap-1"] }); assert.ok(!r.isError, said(r)); assert.match(said(r), /land-logo/); assert.match(said(await now.use("describe_sound", { files: ["kit:nothing"] })), /no built-in sound/); });
test("one film, from the first page to the check", async () => {
  const first = await now.use("start_film", { from: "template" }); assert.ok(!first.isError && said(first).includes("film({")); assert.ok((await now.use("start_film", { from: "template" })).isError, "never over an existing page");
  await now.use("write_page", { file: "film.html", edits: [{ old: "Lunch, cooked at home", new: "Made by a test" }, { old: "width: 1920, height: 1080, fps: 60", new: "width: 1920, height: 1080, fps: 24" }] });
  const still = await now.use("look", { file: "film.html", at: [0, 2.6] }); assert.equal(seen(still).length, 1, said(still)); assert.equal(seen(still)[0].mimeType, "image/jpeg"); assert.ok(Buffer.from(seen(still)[0].data, "base64").length > 8000);
  const strip = await now.use("look", { file: "film.html", how: "strip", at: [1.6], seconds: 0.3 }); assert.equal(seen(strip).length, 1, said(strip));
  let r = await now.use("render", { page: "film.html", file: "film.mp4", draft: true }, { progressToken: "p1" }); while (/Still rendering/.test(said(r))) r = await now.use("render", { job: /job "(r\d+)"/.exec(said(r))[1] });
  assert.ok(!r.isError, said(r)); assert.ok(fs.statSync(path.join(work, "film.mp4")).size > 20_000); assert.ok((await now.use("render", { page: "film.html", file: "film.mp4" })).isError, "a finished film is not replaced silently");
  const steps = now.notes.filter((n) => n.method === "notifications/progress"); assert.ok(steps.every((n, i) => n.params.progressToken === "p1" && (!i || n.params.progress > steps[i - 1].params.progress)));
  const c = await now.use("check_film", { film: "film.mp4" }); assert.match(said(c), /to fix/); assert.equal(seen(c).length, 1); assert.equal(seen(await now.use("look", { file: "film.mp4", how: "phone" })).length, 1);
});
test("cancelled work stops and stays silent; closing the line ends the program", async () => {
  const one = connect(true); let spoke = false; one.ask("tools/call", { name: "check_film", arguments: { film: "film.mp4" } }).then(() => { spoke = true; }); await new Promise((ok) => setTimeout(ok, 150)); one.tell("notifications/cancelled", { requestId: one.id() });
  assert.ok((await one.ask("server/discover")).result); await new Promise((ok) => setTimeout(ok, 900)); assert.equal(spoke, false); const t = Date.now(); await one.end(); assert.ok(Date.now() - t < 3000);
});
