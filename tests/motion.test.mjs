// node --test tests/motion.test.mjs
import test from "node:test"; import assert from "node:assert/strict";
import * as m from "../skills/motion-director/kit/motion.js";
const near = (a, b, e = 1e-3, msg) => assert.ok(Math.abs(a - b) <= e, msg ?? `${a} should be ${b}`);

test("easings start at 0, end at 1 and never go backwards", () => {
  for (const [name, f] of Object.entries(m.ease)) { near(f(0), 0); near(f(1), 1); let last = 0; for (let k = 0; k <= 1; k += 0.01) { assert.ok(f(k) >= last - 1e-6, name); last = f(k); } }
  assert.ok(m.ease.enter(0.3) > 0.7, "enter is mostly there early"); assert.ok(m.ease.handoff(0.7) < 0.45, "handoff is still speeding up");
});
test("bezier matches the CSS ease-in-out curve", () => { near(m.bezier(0.42, 0, 0.58, 1)(0.5), 0.5, 1e-5); near(m.bezier(0.25, 0.1, 0.25, 1)(0.5), 0.8024, 1e-3); });
test("springs solve the real spring equation", () => {
  for (const o of [{ duration: 0.5, bounce: 0 }, { duration: 0.6, bounce: 0.3 }, { duration: 0.4, bounce: 0.15, velocity: 3 }]) {
    const f = (t) => m.spring(t, o), w = (2 * Math.PI) / o.duration, z = 1 - o.bounce, h = 1e-4;
    for (const t of [0.05, 0.2, 0.45]) { const a = (f(t + h) - 2 * f(t) + f(t - h)) / h ** 2, v = (f(t + h) - f(t - h)) / (2 * h); near(a + 2 * z * w * v + w * w * (f(t) - 1), 0, w * w * 1e-3); }
    near(f(5), 1); near(f(0), 0); near(f(1e-5) / 1e-5, o.velocity ?? 0, 0.05, "starts at the given speed");
  }
  assert.ok(Math.max(...Array.from({ length: 200 }, (_, i) => m.spring(i / 100, { bounce: 0 }))) <= 1 + 1e-9, "no overshoot without bounce");
  assert.ok(Math.max(...Array.from({ length: 200 }, (_, i) => m.spring(i / 100, { bounce: 0.3 }))) > 1.02, "bounce overshoots");
});
test("an interrupted track has no jump in place or speed", () => {
  const f = m.track([[0, 0], [1, 500, { duration: 0.8, bounce: 0.2 }], [1.15, -200, { duration: 0.5 }]]);
  for (let t = 0.9; t < 2; t += 0.001) { assert.ok(Math.abs(f(t + 0.001) - f(t)) < 12, "place"); }
  near(m.speed(f, 1.1499), m.speed(f, 1.1503), 40, "speed carries over"); near(f(9), -200); near(f(0.5), 0);
});
test("the front edge leads, whichever way it goes, and the length comes back", () => {
  const e = m.edges([[0, 100], [1, 900], [2, 300]], 60);
  assert.ok(e(1.12).len > 200, "stretches going right"); assert.ok(e(1.12).b - 900 > -400 && e(1.12).a < 500);
  assert.ok(e(2.12).len > 150, "stretches going left"); near(e(0.5).len, 60); near(e(6).len, 60, 0.01); near(e(6).mid, 300, 0.01);
});
test("a drop obeys gravity and gets quieter", () => {
  const o = { height: 100, fall: 0.5, keep: 0.4 }; near(m.drop(0.25, o).up, 75); near(m.drop(0.5, o).up, 0, 1e-6);
  let peak = 0; for (let t = 0.5; t < 0.5 + 2 * 0.5 * Math.sqrt(0.4); t += 0.001) peak = Math.max(peak, m.drop(t, o).up); near(peak, 40, 0.1);
  for (let t = 0; t < 4; t += 0.002) assert.ok(Math.abs(m.drop(t + 0.002, o).up - m.drop(t, o).up) < 1, "no jumps"); near(m.drop(20, o).up, 0); assert.ok(m.drop(20, o).force < 0.2);
});
test("squash keeps the area", () => { for (const k of [-0.5, 0, 0.3]) { const s = m.squash(k); near(s.along * s.across, 1, 1e-12); } });
test("stagger fits the time it is given", () => { const all = Array.from({ length: 40 }, (_, i) => m.stagger(i, 40, { step: 0.05, most: 0.6 })); near(Math.max(...all), 0.6); near(m.stagger(2, 5, { from: "center" }), 0); near(m.stagger(0, 5, { from: "center" }), 0.1); });
test("beats and speech", () => { const b = m.beats(120, 0.25); near(b.at(3), 1.75); near(b.near(1.7), 1.75); near(b.bar(1), 2.25); const w = m.speak("Say it once, then stop."); assert.equal(w.length, 5); assert.ok(w[3].at - w[2].until > 0.1, "a comma is a breath"); });
test("chance is repeatable and spread out", () => { const v = Array.from({ length: 5000 }, (_, i) => m.hash(i, 3)); assert.deepEqual(v.slice(0, 5), Array.from({ length: 5 }, (_, i) => m.hash(i, 3))); near(v.reduce((a, b) => a + b) / 5000, 0.5, 0.02); assert.equal(new Set(v).size > 4990, true); for (let t = 0; t < 5; t += 0.01) assert.ok(Math.abs(m.wander(t + 0.01, 2) - m.wander(t, 2)) < 0.06); });
test("cover reaches the farthest corner", () => { near(m.cover(100, 100, 1920, 1080), Math.hypot(1820, 980)); });
test("colour mixing and contrast", () => { assert.equal(m.mixColor("#ff4b1f", "#101114", 0), "#ff4b1f"); assert.equal(m.mixColor("#000000", "#ffffff", 0.5), "#636363"); near(m.contrast("#000", "#fff"), 21, 0.01); near(m.contrast("#767676", "#ffffff"), 4.54, 0.02); assert.match(m.mixColor("#ff0000", "#0000ff", 0.5), /^#[0-9a-f]{6}$/); });
test("numbers", () => { assert.equal(m.count(1284.6), "1,285"); assert.equal(m.count(1234567.891, 2), "1,234,567.89"); near(m.zoom(1, 100, 0.5), 10); near(m.readTime("123456789012345"), 1.4); });
test("a slide really stops: no creeping at the end, no way past it", () => {
  for (const f of [m.ease.slide, m.ease.cruise, m.travel(0.5, 0.1)]) { let last = 0; assert.equal(f(0), 0); assert.equal(f(1), 1); for (let k = 0; k <= 1; k += 0.001) { const v = f(k); assert.ok(v >= last && v <= 1); last = v; } }
  near(m.travel(0.2, 0.2)(0.5), 0.5, 1e-9); const v = (k) => m.speed(m.ease.cruise, k, 1e-4); near(v(0.3), v(0.7), 1e-6); assert.ok(m.ease.slide(0.9) < 0.995, "still moving shortly before the end");
});
