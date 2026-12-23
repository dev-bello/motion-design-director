// One second. The brief was one sentence: "A short film that makes people stop throwing food away."
//
// The idea: somebody packed this loaf about 3,500 years ago, and nobody threw it away. Ours does not make it to Friday.
// One photo, one camera, no cuts. The old loaf is in every frame: first a planet, then bread, then one of 11,574.
// The moment: one real second. Households throw away more than a billion meals a day (UN Environment Programme, Food Waste
// Index Report 2024). A billion divided by 86,400 seconds is 11,574. That many loaves fall, in exactly one second.
//
// Photo: Loaf of Bread, ca. 1491-1473 BCE, The Metropolitan Museum of Art, public domain. Found and cut out by scout.py.
import { film, type } from "/kit/stage.js";
import { clamp, count, during, ease, hash, mix, mixColor, spring, track, wander } from "/kit/motion.js";

const W = 1920, H = 1080, SKY = "#A9CBEA", NIGHT = "#08070A", INK = "#17120E", PAPER = "#F6F1E9", MEALS = 11574;
const T = { mars: 0.35, back: 1.8, lamp: 3.15, years: 4.9, now: 7.1, kept: 7.35, waste: 9.05, far: 11.35, that: 11.85, tick: 13.9, tock: 14.9, open: 16.15, home: 16.45, old: 17.4, yours: 18.8, off: 20.3, end: 21.3 };
const FONT = { family: "Bricolage Grotesque", weight: 800, tracking: -0.045 };

// ---------- the camera: how wide the loaf is on the screen, and where. One move from the first frame to the last ----------
const wide = (t) => Math.exp(track([[-1, Math.log(3500)], [T.back, Math.log(820), { duration: 1.25 }], [T.waste - 0.15, Math.log(560), { duration: 0.9 }], [T.far, Math.log(37), { duration: 1.05 }], [T.home, Math.log(820), { duration: 1.1 }], [T.off + 0.05, Math.log(3500), { duration: 0.95 }]])(t) - 0.045 * (t < T.back + 1 ? t : 0) + 0.045 * (T.back + 1) * during(t, T.back, 1.2));
const near = (t) => 1 - during(t, T.back, 1.15, ease.camera) + during(t, T.off, 0.9, ease.camera);                                  // 1: skimming over the crust
const aside = (t) => during(t, T.waste - 0.15, 0.8, ease.camera) * (1 - during(t, T.far, 0.9, ease.camera));                             // makes room for two lines
const tiny = (t) => during(t, T.far, 1, ease.camera) - during(t, T.home, 1.05, ease.camera);
// the lamp: one low light in the dark, a room when it is switched on, a sun when the years run
const years = (t) => during(t, T.years, T.now - T.years, ease.slide), lit = (t) => during(t, T.lamp, 0.06, ease.linear) - during(t, T.off, 0.06, ease.linear);
const sun = (t) => 235 + 1080 * years(t);

// ---------- the sound: a flight, a switch, a clock, bread. No music ----------
const cues = () => {
  const list = [{ at: 0.8, file: "sweep", gain: -13, length: 3.2 }, { at: T.back + 0.5, file: "whoosh-deep", gain: -8 }, { at: T.lamp, file: "switch-on", gain: -1 }, { at: T.lamp, file: "tap-1", gain: -8 }];
  for (let i = 1, t = T.years; i < 34; i++) { while (years(t) < i / 34 && t < T.now) t += 0.002; list.push({ at: t, file: "tick-*", gain: -13 - 3 * hash(i, 4), pan: 0.3 * Math.cos(sun(t) / 57.3) }); }
  for (const k of [0.17, 0.5, 0.83]) list.push({ at: T.years + (T.now - T.years) * k, file: "whoosh-round", gain: -13, pan: k * 1.4 - 0.7 });
  list.push({ at: T.now, file: "land-stone", gain: -5 }, { at: T.now, file: "knock", gain: -7, pitch: -5 }, { at: T.waste + 0.12, file: "whoosh-round", gain: -13 }, { at: T.waste + 0.5, file: "land-soft-3", gain: -8 }, { at: T.far + 0.45, file: "whoosh-deep", gain: -7 }, { at: T.far + 1.02, file: "tap-2", gain: -15 });
  list.push({ at: T.tick, file: "knock", gain: -2, pitch: 7 }, { at: T.tock, file: "rise-short", gain: -9, hit: "end" });                                                                        // tick
  for (let i = 0; i < 58; i++) list.push({ at: T.tick + 0.03 + 0.95 * (i + hash(i, 8)) / 58, file: ["land-soft-*", "knock", "land-soft-*", "pop-*"][i % 4], gain: -15 + 7 * (i / 58) - (i % 4 === 3 ? 5 : 0), pitch: Math.round(-7 + 9 * hash(i, 9)), pan: 1.7 * hash(i, 10) - 0.85 });
  list.push({ at: T.tock, file: "knock", gain: -1, pitch: 2 }, { at: T.tock, file: "land-heavy", gain: -1 }, { at: T.open, file: "latch", gain: -4 }, { at: T.open + 0.3, file: "whoosh-deep", gain: -4 }, { at: T.home + 1.02, file: "land-soft-1", gain: -6 });     // tock, and nothing
  list.push({ at: T.yours + 0.1, file: "chime", gain: -12, pitch: -5 }, { at: T.off, file: "switch-off", gain: -2 }, { at: T.off + 0.5, file: "whoosh-deep", gain: -11, length: 1 });
  return { effects: list, room: -51 };
};

// ---------- pictures and words, once ----------
let say, crumbs, shade; const CELL = 96, KINDS = 24;
async function load(s) {
  const loaf = await createImageBitmap(await (await fetch("loaf.webp")).blob());
  s.relief("loaf", loaf, { w: 1000, rough: 0.8 });
  s.card("shade", 1300, 1200, (c) => { c.filter = "blur(26px)"; c.drawImage(loaf, 150, 170, 1000, (1000 * loaf.height) / loaf.width); c.filter = "none"; c.globalCompositeOperation = "source-in"; c.fillStyle = "#0A1826"; c.fillRect(0, 0, 1300, 1200); }, "", 0.5);
  // small copies for the second: turned, lighter and darker, each with a thin shadow so that they stay apart in the heap
  crumbs = new OffscreenCanvas(CELL * KINDS, CELL); const c = crumbs.getContext("2d");
  for (let i = 0; i < KINDS; i++) { c.save(); c.translate((i + 0.5) * CELL, CELL / 2); c.rotate(6.28 * hash(i, 1)); c.filter = `brightness(${0.72 + 0.5 * hash(i, 2)}) saturate(1.15) drop-shadow(0 0 5px #1d0b04)`; c.drawImage(loaf, -36, -29, 72, 58); c.restore(); }
  const t = (text, size = 190, more) => type(text, { ...FONT, size, ...more });
  say = { mars: t("This is not Mars."), bread: t("It’s bread."), kept: t("Nobody threw it away."), we: t("We throw away"), day: t("a billion meals a day."), that: t("One second of that:"), meals: t("meals", 150), old: t("Too old to eat."), yours: t("Yours isn’t."), source: t("UN Environment Programme, Food Waste Index 2024", 34, { weight: 500, tracking: 0 }) };
}
/** a line of words: rises into place letter by letter, leaves upwards, quicker */
function line(c, word, y, from, to, t, color, x = (W - word.w) / 2) {
  if (t < from - 0.05 || t > to + 0.35) return;
  word.draw(c, x, y, { color, each: (g) => { const a = spring(t - from - g.i * 0.012, { duration: 0.42, bounce: 0.1 }), b = during(t, to + g.i * 0.004, 0.2, ease.exit); return { dy: 90 * (1 - a) - 60 * b, alpha: clamp(a * 1.6) * (1 - b) }; } });
}

// ---------- the second ----------
const FALL = 0.3, level = (t, x) => H + 60 - (H + 160) * clamp(t - T.tick) - 70 * wander(x / 420, 3) * Math.sin(3.14 * clamp(t - T.tick));     // how high the heap has come
function heap(c, t) {
  if (t < T.tick - FALL || t > T.open + 1) return;
  for (let i = 0; i < MEALS; i++) {
    const lands = T.tick + (i + 1) / MEALS, long = FALL * (0.8 + 0.4 * hash(i, 11)), k = (t - lands) / long + 1; if (k <= 0) break;            // they land evenly: 11,574 in one second, not one more
    const x = W * hash(i, 12), rest = level(lands, x) + 70 * (hash(i, 13) - 0.3), size = 31 + 15 * hash(i, 14), go = t - T.open - 0.22 * (1 - rest / H) - 0.07 * hash(i, 15);
    const y = (k < 1 ? mix(-70, rest, k * k) : rest) + (go > 0 ? 2900 * go * go : 0); if (y > H + 50) continue;
    c.drawImage(crumbs, (i % KINDS) * CELL, 0, CELL, CELL, x - size * 0.66, y - size * 0.66, size * 1.33, size * 1.33);
  }
}
function number(c, t) { // dark on the sky, light on the bread: the colour turns where the heap has arrived
  if (t < T.tick - 0.06 || t > T.open + 0.4) return;
  const now = c.now, n = type(count(Math.min(MEALS, Math.floor(MEALS * clamp(now - T.tick)))), { ...FONT, size: 420, tracking: -0.025, tabular: now < T.tock }), gone = during(t, T.open, 0.3, ease.exit);
  for (const [edge, color] of [[-60, INK], [H + 60, PAPER]]) { c.save(); c.beginPath(); c.moveTo(0, edge); for (let x = 0; x <= W; x += 40) c.lineTo(x, level(t, x) - 20); c.lineTo(W, edge); c.clip(); if (color === PAPER) { c.shadowColor = "#1d0b04"; c.shadowBlur = 70; } for (let i = 0; i < (color === PAPER ? 2 : 1); i++) { n.draw(c, (W - n.w) / 2, 610 + 900 * gone, { color }); say.meals.draw(c, (W - say.meals.w) / 2, 800 + 900 * gone, { color }); } c.restore(); }
}

film({
  width: W, height: H, fps: 60, seconds: T.end, samples: 20, load, cues, ground: (t) => mixColor(NIGHT, SKY, lit(t)),
  draw(s, t) {
    const w = wide(t), n = near(t), small = tiny(t), on = lit(t), run = years(t), scale = w / 1000;
    // close by we look at the crater, further away at the whole loaf
    const x = mix(960, 1010 - 46 * t, n) + 0.062 * w * n, y = mix(mix(694 + 100 * aside(t), 520, n), 540, small) + 0.07 * w * n;
    const from = mix(312 - 9 * t, sun(t), on), high = mix(13, 38, on), far = 0.085 * w;
    if (on > 0) s.put("shade", { x: x - Math.cos(from / 57.3) * far, y: y - Math.sin(from / 57.3) * far + 0.02 * w, scale, alpha: 0.5 * on });
    s.camera({ focus: 0, aperture: 46 * n });
    s.put("loaf", { x, y, scale, rx: 42 * n, lamp: { from, height: high, dark: mix(0.015, 0.4, on), power: mix(1.75, 1.02, on) } });
    s.camera();
    s.paint((c) => {
      heap(c, t); number(c, t);
      line(c, say.mars, 930, T.mars, T.back - 0.15, t, PAPER, 120);
      line(c, say.bread, 262, T.lamp + 0.08, T.years - 0.35, t, INK);
      if (t > T.years - 0.25 && t < T.kept + 0.3) { const now = c.now < T.now ? Math.floor(c.now * 15) / 15 : c.now, v = Math.round(mix(-1490, 2026, years(now))) || 1, year = type(v < 0 ? `${-v} BC` : `${v}`, { ...FONT, size: 250, tabular: years(now) > 0 && years(now) < 1 }), a = spring(t - T.years + 0.2, { duration: 0.4 }), b = during(t, T.kept - 0.02, 0.2, ease.exit); year.draw(c, (W - year.w) / 2, 282 + 90 * (1 - a) - 60 * b, { color: INK, alpha: clamp(a * 1.6) * (1 - b) }); }
      line(c, say.kept, 262, T.kept + 0.12, T.waste - 0.2, t, INK);
      line(c, say.we, 196, T.waste, T.far + 0.1, t, INK); line(c, say.day, 376, T.waste + 0.35, T.far + 0.13, t, INK); line(c, say.source, 462, T.waste + 0.7, T.far + 0.05, t, INK);
      line(c, say.that, 360, T.that, T.tick - 0.42, t, INK);
      line(c, say.old, 262, T.old, T.yours - 0.2, t, INK); line(c, say.yours, 262, T.yours, T.off - 0.1, t, INK);
    });
  },
});
