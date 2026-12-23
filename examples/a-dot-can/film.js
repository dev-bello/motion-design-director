// A dot can. Twenty seconds, one dot, three colours, no cuts.
//
// The idea: strip motion design down to the least there can be, one dot, and see how much it can still say.
// Every word is acted out, never decorated. The dot is on screen in every frame, and each scene is made from the one
// before it: a jump is the camera move, a disguise becomes the night, a line becomes a switch, a song, a price, a street.
import { box, dot, film, type } from "/kit/stage.js";
import { beats, clamp, count, cover, during, ease, edges, hash, mix, mixColor, speed, spring, squash, track, wander } from "/kit/motion.js";

const W = 1920, H = 1080, PAPER = "#F4F2EE", INK = "#121212", HOT = "#FF4B1F", DIM = "#4A4A4D";
const LETTERS = { family: "Instrument Sans", weight: 700, tracking: -0.035 };

// ---------- the score: when everything happens, in seconds, on a half-second beat ----------
const T = {
  leap: 0.95, f: 2, a: 2.5, l: 3, ll: 3.25,                                    // a dot can / fall
  pill: 3.7, wide: 4.2, snap: 4.72,                                            // stretch
  word: 4.85, drop: 5.22, jump: 5.5, sit: 5.95, hide: 6.1, peek: 6.5,                      // hide
  night: 6.9, switch: 7.25, flip: 7.6, song: 8, price: 8.75, place: 9.5,       // be a switch, a song, a price, a place
  crowd: 10.25, out: 12.25, fill: 13.4, suck: 14.55, stop: 14.9,               // a crowd / stand out / fill the room / stop
  wipe: 16.1, ask: 16.55, home: 18.9, end: 20,                                   // now imagine your product
};
const beat = beats(120), C = { x: 960, y: 610 };                                // C: where the dot sits while the world changes around it

// ---------- the sound: every contact has one, nothing else does. All of them come from kit/sounds, there is no music ----------
const hit = (at, file, gain, more) => ({ at, file, gain, ...more });
const cues = [
  hit(T.leap + 0.06, "flick-1", -9), ...[T.f, T.a, T.l, T.ll].map((at, i) => hit(at, "knock", -3, { pitch: [-4, 0, 3, 8][i], pan: [-0.35, -0.12, 0.12, 0.3][i] })),       // four letters, four notes
  hit(T.pill + 0.05, "pop-2", -7, { pitch: -5 }), hit(T.pill + 0.18, "whoosh-round", -9), hit(T.wide + 0.1, "whoosh", -11, { pitch: 3 }), hit(T.snap + 0.24, "flick-2", -7, { pan: 0.5 }),
  hit(T.word + 0.16, "page-1", -9), hit(T.drop, "land-soft-2", -3, { pan: 0.6 }), hit(T.jump + 0.06, "flick-3", -10, { pan: 0.4 }), hit(T.sit, "land-soft-1", -3), hit(T.sit, "tap-2", -7), hit(T.hide + 0.03, "switch-off", -9), hit(T.peek + 0.12, "pop-1", -14, { pitch: 5 }),
  hit(T.night + 0.24, "whoosh-deep", -6), hit(T.switch + 0.04, "tick-1", -10), hit(T.flip, "switch-on", -2), hit(T.flip, "tap-1", -8),
  ...[0, 7, 4, 12].map((pitch, i) => hit(T.song + i * 0.1875, "chime", -9 - i, { pitch, pan: [0, -0.4, 0.4, 0][i] })),                                                     // a song: four notes are enough
  hit(T.price + 0.04, "coins", -11), ...[0.1, 0.17, 0.25, 0.34, 0.45, 0.58].map((d, i) => hit(T.price + d, "tick-*", -12 - i)),
  hit(T.place + 0.12, "whoosh", -10, { pitch: -4 }), hit(T.place + 0.42, "land-heavy", -4), hit(T.place + 0.42, "tap-3", -6),
  ...Array.from({ length: 14 }, (_, i) => hit(T.crowd + 0.04 + 0.62 * (i / 13) ** 1.35 + 0.018 * hash(i, 23), "pop-*", -11 - i * 0.7, { pan: 0.9 * (hash(i, 21) * 2 - 1), pitch: Math.round(hash(i, 22) * 8) - 4 })),       // a crowd arrives
  ...[0.46, 1.21].flatMap((d, i) => [hit(T.crowd + d, "land-stone", -13 + i), hit(T.crowd + d, "land-soft-*", -10 + i, { pitch: -5 })]),                                       // and jumps
  hit(T.out + 0.36, "chime", -6, { pitch: 5 }), hit(T.out + 0.72, "land-soft-3", -4), hit(T.fill + 0.2, "whoosh-deep", -4), hit(T.fill + 0.34, "land-heavy", 0),
  hit(T.stop, "rise-short", -7, { hit: "end" }), hit(T.stop, "land-heavy", -1), hit(T.stop, "latch", -3),                                                               // then more than a second of nothing
  hit(T.wipe + 0.2, "whoosh", -6), hit(T.ask + 0.3, "tap-3", -6), hit(T.ask + 0.3, "bell", -12), hit(T.home + 0.06, "flick-1", -9), hit(T.home + 0.5, "tap-1", -4), hit(T.home + 0.5, "chime", -13, { pitch: -5 }),
];

// ---------- the words ----------
let say, tops = {}, at = {};
function load() {
  const c = document.createElement("canvas").getContext("2d"), top = (ch, size) => { c.font = `700 1000px "Instrument Sans"`; return (c.measureText(ch).actualBoundingBoxAscent * size) / 1000; };
  const t = (text, size, more) => type(text, { ...LETTERS, size, ...more });
  say = { can: t("A dot can", 300), fall: t("fall", 900), stretch: t("stretch", 290), hide: t("hıde", 640), be: t("be a", 150), stand: t("stand out", 150), fill: t("fill", 420), room: t("the room", 420), stop: t("stop", 620), now: t("Now imagine", 240), your: t("your product", 240), num: t("0", 118, { tabular: true }) };
  for (const w of ["switch", "song", "price", "place", "crowd"]) say[w] = t(w, 150);
  say.space = t("be a s", 150).w - say.be.w - t("s", 150).w;
  tops = { f: top("f", 900), a: top("a", 900), l: top("l", 900), i: top("i", 640), gap: top("ı", 640) };
  // where things sit
  at.can = { x: (W - say.can.w - 100) / 2, y: 640 }; at.end0 = { x: at.can.x + say.can.w + 52, y: 640 - 34 };
  at.fall = { x: (W - say.fall.w) / 2, y: 1140 }; at.hop = say.fall.glyphs.map((g, i) => ({ x: at.fall.x + g.x + g.w * (i ? 0.5 : 0.62), y: at.fall.y - [tops.f, tops.a, tops.l, tops.l][i] - 70 }));
  at.hide = { x: (W - say.hide.w) / 2, y: 790 }; const i = say.hide.glyphs[1]; at.sit = { x: at.hide.x + i.x + i.w / 2, y: at.hide.y - tops.gap - 50 - 26, r: 50 }; at.stand = { x: 1780, y: at.hide.y - 70 };
  at.stop = { x: (W - say.stop.w - 130) / 2, y: 740 }; at.end1 = { x: at.stop.x + say.stop.w + 74, y: 740 - 52, r: 52 };
  at.now = { x: (W - say.your.w - 80) / 2, y: 500 }; at.end2 = { x: at.now.x + say.your.w + 42, y: 750 - 27, r: 27 };
}

// ---------- the dot ----------
/** thrown from p to q in the time between t0 and t1, under gravity g */
const hop = (t, t0, p, t1, q, g = 4600) => { const s = t - t0, d = t1 - t0, v = (q.y - p.y - 0.5 * g * d * d) / d; return { x: mix(p.x, q.x, s / d), y: p.y + v * s + 0.5 * g * s * s }; };
const climb = (t) => 1450 * during(t, 1.0, 0.8, ease.camera);                   // the camera follows the leap, so the world rushes down

function place(t) { // the centre of the dot, for the parts where it is a dot
  const [f, a, l, ll] = at.hop;
  if (t < T.leap) return at.end0;
  if (t < T.f) { const up = clamp((t - T.leap) / 0.5), fall = clamp((t - 1.52) / (T.f - 1.52)), x = mix(at.end0.x, f.x, during(t, T.leap, T.f - T.leap, ease.linear)); return { x, y: mix(mix(at.end0.y, 128, 1 - (1 - up) ** 2.4), f.y, fall ** 2) }; }
  if (t < T.a) return hop(t, T.f, f, T.a, a);
  if (t < T.l) return hop(t, T.a, a, T.l, l);
  if (t < T.ll) return hop(t, T.l, l, T.ll, ll);
  if (t < T.pill) return hop(t, T.ll, ll, T.pill, { x: 960, y: 540 });
  if (t < T.jump) return { x: 1780, y: mix(540, at.stand.y, clamp((t - T.snap - 0.3) / (T.drop - T.snap - 0.3)) ** 2) };
  if (t < T.sit) return hop(t, T.jump, at.stand, T.sit, at.sit, 11000);
  if (t < T.night) return { x: at.sit.x, y: at.sit.y - 16 * bell(t, T.peek, 0.26) };
  if (t < T.wipe) { const k = spring(t - T.night - 0.2, { duration: 0.55, bounce: 0.12 }); return { x: mix(at.sit.x, C.x, k), y: mix(at.sit.y, C.y, k) }; }
  if (t < T.home) return at.end2;
  return t < T.home + 0.5 ? hop(t, T.home, at.end2, T.home + 0.5, at.end0, 5200) : at.end0;
}
const bell = (t, start, long) => { const k = clamp((t - start) / long); return Math.sin(Math.PI * k) ** 2; };
// how it deforms: flat against the floor, long along its path. Nothing snaps: a real ball takes two or three frames to flatten
const taps = [T.f, T.a, T.l, T.ll], lands = [T.drop, T.sit, T.home + 0.5], leaves = [[T.leap, 0.26, 0.34], [T.jump, 0.16, 0.36], [T.home, 0.18, 0.34]];
function flat(t) {
  let q = 0;
  for (const w of taps) q -= 0.42 * bell(t, w - 0.016, 0.07);
  for (const w of lands) if (t > w) q -= 0.62 * Math.exp(-14 * (t - w)) * Math.sin(34 * (t - w));
  for (const [w, long, how] of leaves) q -= how * during(t, w - long, long * 0.8, ease.camera) * (1 - during(t, w, 0.05, ease.linear));
  return q;
}
function theDot(t) {
  const p = place(t), dx = speed((x) => place(x).x, t - 0.004), dy = speed((x) => place(x).y - (x < T.f ? climb(x) : 0), t - 0.004);
  let near = 1; for (const w of [...taps, ...lands, ...leaves.map((l) => l[0])]) near = Math.min(near, clamp(Math.abs(t - w) / 0.04));
  const r = t < T.leap + 0.6 ? mix(34, 70, during(t, T.leap, 0.6, ease.camera)) : t < T.jump ? 70 : t < T.night ? mix(70, at.sit.r, during(t, T.jump, 0.4)) : t < T.home ? 27 : mix(27, 34, during(t, T.home, 0.5));
  return { ...p, r, flat: flat(t), long: clamp((Math.hypot(dx, dy) - 1300) / 9000, 0, 0.34) * near, angle: Math.atan2(dy, dx) };     // round when slow, long only when fast
}
const ink = (t) => (t < T.hide || t >= T.night ? HOT : mixColor(mixColor(HOT, INK, during(t, T.hide, 0.07, ease.linear)), HOT, bell(t, T.peek, 0.26)));
function drawDot(c, d, color) { const f = squash(d.flat), l = squash(d.long); c.save(); c.translate(d.x, d.y + d.r * (1 - f.along)); c.scale(f.across, f.along); c.rotate(d.angle); c.scale(l.along, l.across); dot(c, 0, 0, d.r).fillStyle = color; c.fill(); c.restore(); }

// ---------- stretch: the dot is the pill, the word lives inside it ----------
function pill(t) {
  const half = 70 + 590 * spring(t - T.pill, { duration: 0.5, bounce: 0.3 }) + 230 * spring(t - T.wide, { duration: 0.42, bounce: 0.3 }) - 46 * bell(t, T.snap - 0.16, 0.3), gone = during(t, T.snap, 0.3, ease.handoff);
  const tall = 140 + 200 * spring(t - T.pill, { duration: 0.42, bounce: 0.35 }) - 66 * spring(t - T.wide, { duration: 0.42, bounce: 0.3 });
  return { a: mix(960 - half, 960 + 890 - 140, gone), b: mix(960 + half, 960 + 890, gone), h: mix(tall, 140, gone ** 2) };
}

// ---------- one line that keeps becoming something else (everything is measured from the dot) ----------
const ROUTE = [[0, 0], [-150, 0], [-150, -190], [-430, -190], [-430, 210], [-820, 210], [-820, 640]], legs = ROUTE.slice(1).map((p, i) => Math.hypot(p[0] - ROUTE[i][0], p[1] - ROUTE[i][1])), road = legs.reduce((x, y) => x + y);
const route = (u) => { let d = u * road, i = 0; while (i < legs.length - 1 && d > legs[i]) d -= legs[i++]; const k = d / legs[i]; return [mix(ROUTE[i][0], ROUTE[i + 1][0], k), mix(ROUTE[i][1], ROUTE[i + 1][1], k)]; };
const market = (x) => 0.36 * x + 150 * wander(x / 330, 5) + 52 * wander(x / 110, 9) + 20 * wander(x / 40, 2);
const chart = (x, t) => { const now = (t - T.price) * 420; return market(now) - market(now - x); };                          // height of the line x pixels left of the dot
const turn = (t, when, o = { duration: 0.5, bounce: 0.14 }) => spring(t - when, o);

function world(s, t) {
  const on = turn(t, T.flip, { duration: 0.34, bounce: 0.25 }), song = turn(t, T.song), price = turn(t, T.price), spot = turn(t, T.place, { duration: 0.7 }), crowd = turn(t, T.crowd, { duration: 0.5 }), out = turn(t, T.out, { duration: 0.7 });
  const back = turn(t, T.crowd + 0.1, { duration: 1.7 }) - turn(t, T.out, { duration: 0.9 }), tilt = 56 * spot + 13 * back, cs = Math.cos((tilt * Math.PI) / 180), sn = Math.sin((tilt * Math.PI) / 180);
  s.camera({ z: 1500 * back + 40 * spot * (t - T.place), y: 40 * back, focus: 0, aperture: 30 * spot + 26 * out, lens: 34 });
  const ground = (x, y, up = 0) => [C.x + x, C.y + y * cs - up * sn, y * sn + up * cs];                                     // a point on the tilting floor
  const lift = 150 * bell(t, T.place - 0.02, 0.44) + 210 * bell(t, T.out + 0.1, 0.62) + 0;

  if (spot > 0.01 && t < T.crowd + 0.9) { s.card("map", 2800, 2800, map); s.put("map", { ...C, rx: tilt, alpha: clamp(spot * 1.2) * (1 - during(t, T.crowd, 0.7, ease.camera)), scale: 1.12 - 0.12 * spot }); }

  if (t < T.crowd + 0.3) s.paint((c) => {
    // bars: a voice, then the volume under a price
    if (t > T.song - 0.02 && t < T.place + 0.35) for (let i = -44; i <= 44; i++) {
      const slide = (t - T.song) * 150, j = i + Math.floor(slide / 27), x = i * 27 - (slide % 27), far = Math.abs(x), clear = clamp((far - 78) / 40), born = turn(t, T.song + far / 5200, { duration: 0.36, bounce: 0.3 }), go = clamp(price), gone = turn(t, T.place, { duration: 0.26 });
      const loud = (0.12 + 0.88 * hash(j, 4) ** 1.4) * (0.5 + 0.5 * Math.sin(j * 0.21) ** 2) * (0.82 + 0.5 * beat.pulse(t, 0.12) * Math.exp(-far / 340)), tall = 300 * loud * born * clear, y = chart(far, t);
      const a = mix(-tall / 2, x < 0 ? y + 26 : 0, go), b = mix(tall / 2, x < 0 ? 400 : 0, go) * (1 - gone) + a * gone; if (b - a < 1) continue;
      c.globalAlpha = mix(1, x < 0 ? 0.17 : 0, go); box(c, C.x + x - 5.5, C.y + a, 11, b - a, 6).fillStyle = x < 0 ? PAPER : DIM; c.fill();
    }
    c.globalAlpha = 1; c.lineCap = c.lineJoin = "round";
    const thick = track([[0, 168], [T.song, 9], [T.price, 13], [T.place, 30], [T.crowd, 0]], { duration: 0.4 })(t) * clamp((t - T.switch + 0.12) / 0.12), paint = mixColor(DIM, PAPER, clamp(on));
    if (thick > 0.3) for (const side of [1, -1]) {
      c.beginPath(); for (let i = 0; i <= 180; i++) {
        const u = i / 180; let x, y = 0; const reach = side > 0 ? 156 * (1 - on) * spring(t - T.switch + 0.05, { duration: 0.4, bounce: 0.25 }) : 156 * on; x = side * mix(reach, 1150, song) * u;
        if (side > 0) x *= 1 - clamp(price); else { const w = mix(mix(reach, 1150, song), 1150, price) * u; y = chart(w, t) * price; x = -w; const r = route(u); x = mix(x, r[0], spot); y = mix(y, r[1], spot); }
        const g = ground(x, y), p = s.project(g[0], g[1], g[2]); i ? c.lineTo(p.x, p.y) : c.moveTo(p.x, p.y);
      }
      c.strokeStyle = side > 0 && song > 0.01 ? mixColor(paint, DIM, clamp(song)) : paint; c.lineWidth = thick; c.stroke();
    }
    if (price > 0.01 && spot < 0.99) { const tick = Math.floor((t - T.price) * 15) / 15, v = 480 + (market(tick * 420) - market(0)) * 0.62, n = type(count(v, 2), { ...LETTERS, size: 118, tabular: true }), k = clamp(turn(t, T.price + 0.16, { duration: 0.36 })) * (1 - during(t, T.place - 0.02, 0.2, ease.exit)); n.draw(c, C.x + 116 + 60 * (1 - k), C.y + 41, { color: PAPER, alpha: k }); }
    if (spot > 0.01) for (const when of [T.place + 0.36]) { const k = clamp((t - when) / 0.7); if (k > 0 && k < 1) { c.beginPath(); for (let i = 0; i <= 72; i++) { const a = (i / 72) * 6.2832, g = ground(Math.cos(a) * mix(60, 420, ease.enter(k)), Math.sin(a) * mix(60, 420, ease.enter(k))), p = s.project(...g); i ? c.lineTo(p.x, p.y) : c.moveTo(p.x, p.y); } c.strokeStyle = HOT; c.globalAlpha = (1 - k) ** 1.5; c.lineWidth = 9 * (1 - k) + 1; c.stroke(); c.globalAlpha = 1; } }
  });

  // the crowd: ten thousand people, one of them ours
  const me = ground(0, 0, lift + hopUp(0, t) * (1 - out)), myR = 64 * mix(1, 0.62, back); let drawn = false; const mine = () => { const k = pulse(t); s.dots([{ x: me[0], y: me[1] - myR * 0.86 * sn * clamp(spot), z: me[2] + myR * 0.86 * cs * clamp(spot), r: myR * k, color: HOT }]); drawn = true; };
  if (t > T.crowd - 0.02 && t < T.fill + 0.4) {
    let n = 0; const row = (from, to) => { n = 0; for (let j = from; j < to; j++) for (let i = -50; i < 50; i++) { if (!i && !j) continue; const d = Math.hypot(i, j), life = spring(t - T.crowd - d * 0.016, { duration: 0.42, bounce: 0.3 }); if (life < 0.01) continue; const jx = (hash(i * 131 + j, 1) - 0.5) * 26, jy = (hash(i * 131 + j, 2) - 0.5) * 26, down = clamp(out), size = (17 + 9 * hash(i * 131 + j, 3)) * life * mix(1, 0.5, down), g = ground(i * 92 + jx, j * 92 + jy, size * 0.9 + hopUp(d, t) * (1 - down)); buf.set([g[0], g[1], g[2], size, 0.957, 0.949, 0.933, clamp(life) * clamp((s.project(g[0], g[1], g[2]).y - 330) / 210) * mix(1, 0.2, down) * (1 - during(t, T.fill, 0.3, ease.linear))], n * 8); n++; } if (n) s.dots(buf.subarray(0, n * 8), n); };
    row(-50, 1); mine(); row(1, 50);
  }
  if (!drawn) mine(); return s.project(me[0], me[1] - myR * 0.86 * sn * clamp(spot), me[2] + myR * 0.86 * cs * clamp(spot));
}
const buf = new Float32Array(10000 * 8);
/** a wave that runs outward through the crowd on every other beat */
const hopUp = (d, t) => { let h = 0; for (let w = T.crowd + 0.25; w < T.out - 0.4; w += 0.75) { const s = t - w - d * 0.021; if (s > 0 && s < 0.42) h += 118 * Math.exp(-d / 46) * 4 * (s / 0.42) * (1 - s / 0.42); } return h; };
const pulse = (t) => { let k = 1; for (const w of [T.switch, T.flip, T.song, T.price]) if (t > w) k += 0.13 * Math.exp(-9 * (t - w)); return k * spring(t - T.night - 0.12, { duration: 0.36, bounce: 0.25 }); };
function map(c, w, h) { // a city seen from above: blocks, one park, one river
  c.fillStyle = "#1C1C1F"; const xs = [], ys = []; let x = -40, y = -40, i = 0; while (x < w) { const s = 190 + 170 * hash(i++, 7); xs.push([x, s - 34]); x += s; } while (y < h) { const s = 170 + 150 * hash(i++, 8); ys.push([y, s - 34]); y += s; }
  const g = c.createRadialGradient(w / 2, h / 2, 200, w / 2, h / 2, w / 2); g.addColorStop(0, "#fff"); g.addColorStop(1, "#fff0");
  xs.forEach(([bx, bw], a) => ys.forEach(([by, bh], b) => { c.fillStyle = a === 9 && b > 2 && b < 6 ? "#26262A" : hash(a * 31 + b, 3) > 0.82 ? "#242428" : "#1C1C1F"; const split = hash(a * 17 + b, 5) > 0.55; box(c, bx, by, bw, split ? bh * 0.48 : bh, 10); c.fill(); if (split) { box(c, bx, by + bh * 0.56, bw, bh * 0.44, 10); c.fill(); } }));
  c.strokeStyle = INK; c.lineWidth = 120; c.beginPath(); c.moveTo(w * 0.62, -50); c.bezierCurveTo(w * 0.58, h * 0.3, w * 0.86, h * 0.42, w * 0.8, h + 50); c.stroke(); c.strokeStyle = "#2B2B30"; c.lineWidth = 92; c.stroke();
  // the streets our route uses, cut clear
  c.strokeStyle = INK; c.lineWidth = 58; c.lineJoin = "round"; c.beginPath(); ROUTE.forEach(([a, b], k) => (k ? c.lineTo(w / 2 + a, h / 2 + b) : c.moveTo(w / 2 + a, h / 2 + b))); c.lineTo(w / 2 - 820, h); c.moveTo(w / 2, h / 2); c.lineTo(w, h / 2); c.stroke();
  c.globalCompositeOperation = "destination-in"; c.fillStyle = g; c.fillRect(0, 0, w, h);
}

// ---------- the line of words above the night scenes: only the last word changes ----------
const ROLES = [[T.switch - 0.12, "switch"], [T.song, "song"], [T.price, "price"], [T.place, "place"], [T.crowd, "crowd"]];
function words(c, t) {
  const gap = say.space, full = (w) => say.be.w + gap + say[w].w; let x = (W - full(ROLES[0][1])) / 2; for (let i = 1; i < ROLES.length; i++) x += ((W - full(ROLES[i][1])) / 2 - (W - full(ROLES[i - 1][1])) / 2) * spring(t - ROLES[i][0], { duration: 0.4 });
  const swap = (word, x0, from, to) => word.draw(c, x0, 262, { color: PAPER, each: (g) => { const a = spring(t - from - g.i * 0.014, { duration: 0.34, bounce: 0.12 }), b = during(t, to - 0.15 + g.i * 0.005, 0.12, ease.exit); return { dy: 120 * (1 - a) - 70 * b, alpha: clamp(a * 1.6 - 0.2) * (1 - b), blur: 10 * (1 - clamp(a)) + 8 * b }; } });
  swap(say.be, x, T.night + 0.12, T.out + 0.1); ROLES.forEach(([when, w], i) => { const until = ROLES[i + 1]?.[0] ?? T.out + 0.1; if (t > when - 0.05 && t < until + 0.05) swap(say[w], x + say.be.w + gap, when, until); });
  if (t > T.out && t < T.fill + 0.4) swap(say.stand, (W - say.stand.w) / 2, T.out + 0.12, T.fill + 0.35);
}

// ---------- the film ----------
film({
  width: W, height: H, fps: 60, seconds: T.end, samples: 24, load, cues,
  ground: (t) => (t > T.night + 0.38 && t < T.fill + 0.4 ? INK : PAPER),
  draw(s, t) {
    if (t < T.pill) s.paint((c) => { // a dot can / fall
      if (t < 1.8) say.can.draw(c, at.can.x, at.can.y + climb(t), { color: INK, each: (g) => { const p = t - T.leap - (8 - g.i) * 0.018, push = p > 0 ? 34 * Math.exp(-7 * p) * Math.sin(16 * p) * Math.exp((g.i - 8) / 3) : 0; return { dy: push }; } });
      if (t > 1) fallWord(c, t);
      drawDot(c, theDot(t), ink(t));
    });
    else if (t < T.snap + 0.3) s.paint((c) => { // stretch
      if (t < T.pill + 0.25) fallWord(c, t); if (t > T.word - 0.02) hideWord(c, t);
      const p = pill(t), w = say.stretch.w, k = Math.max(0.02, (p.b - p.a - 230) / w); box(c, p.a, 540 - p.h / 2, p.b - p.a, p.h, p.h).fillStyle = HOT; c.fill(); c.save(); c.clip();
      say.stretch.draw(c, (p.a + p.b) / 2 - w / 2, 540 + say.stretch.low / 2, { color: INK, each: (g) => ({ dx: (g.x + g.w / 2 - w / 2) * (k - 1), sx: k, sy: mix(1, p.h / 340, 0.7), alpha: clamp((k - 0.2) * 3) }) }); c.restore();
    });
    else if (t < T.night + 0.4) s.paint((c) => { // hide
      hideWord(c, t); const d = theDot(t); if (t >= T.night) { const r = mix(at.sit.r, cover(at.sit.x, at.sit.y, W, H) + 20, during(t, T.night, 0.38, ease.camera)); dot(c, at.sit.x, at.sit.y, r).fillStyle = INK; c.fill(); } else drawDot(c, d, ink(t));
    });
    if (t >= T.night && t < T.fill + 0.36) { const p = world(s, t); s.paint((c) => words(c, t)); if (t >= T.fill) room(s, t, p); }
    else if (t >= T.fill + 0.36 && t < T.stop) room(s, t, C);
    else if (t >= T.stop) s.paint((c) => { // stop / now imagine your product / and round again
      const e = edges([[0, at.end1.x], [T.wipe, 150], [T.ask, at.end2.x]], (x) => mix(at.end1.r, at.end2.r, during(x, T.ask, 0.5)) * 2, { lead: 0.3, trail: 0.42, bounce: 0.06 })(t);
      const tall = track([[0, at.end1.r * 2], [T.wipe, 700], [T.ask + 0.24, at.end2.r * 2]], { duration: 0.34 })(t), y = track([[0, at.end1.y], [T.wipe, 540], [T.ask + 0.24, at.end2.y]], { duration: 0.34 })(t), pull = 46 * bell(t, T.wipe - 0.22, 0.3), sweeping = t > T.wipe - 0.22 && t < T.home - 0.2;
      if (t < T.ask) { c.save(); if (t > T.wipe) { c.beginPath(); c.rect(0, 0, e.a + 20, H); c.clip(); } say.stop.draw(c, at.stop.x, at.stop.y, { color: INK }); c.restore(); }
      if (t > T.ask) { c.save(); if (t < T.ask + 0.7) { c.beginPath(); c.rect(0, 0, (e.a + e.b) / 2, H); c.clip(); } for (const [w, y0, n] of [[say.now, at.now.y, 0], [say.your, 750, 1]]) w.draw(c, at.now.x, y0, { color: INK, each: (g) => { const q = t - T.home - (n ? 0.02 : 0.11) - g.i * 0.01; return q > 0 ? { dy: 12000 * q * q, rot: (hash(g.i, n) - 0.5) * 60 * q } : {}; } }); c.restore(); }
      if (t > T.home) say.can.draw(c, at.can.x, at.can.y, { color: INK, each: (g) => ({ dy: 760 * (1 - spring(t - T.home - 0.36 - g.i * 0.016, { duration: 0.4, bounce: 0.1 })) }) });
      if (sweeping || t < T.wipe) { box(c, e.a + pull, y - tall / 2, e.b - e.a, tall, 400).fillStyle = HOT; c.fill(); } else drawDot(c, theDot(t), HOT);
    });
  },
});
function fallWord(c, t) { say.fall.draw(c, at.fall.x, at.fall.y - 1450 + climb(t), { color: INK, each: (g) => { let dy = 0; [T.f, T.a, T.l, T.ll].forEach((when, i) => { const p = t - when - Math.abs(i - g.i) * 0.02; if (p > 0) dy += (i === g.i ? 74 : 12) * Math.exp(-6.5 * p) * Math.sin(17 * p); }); const q = t - T.ll - 0.05 - (3 - g.i) * 0.045; return q > 0 ? { dy: dy + 6400 * q * q, rot: (g.i % 2 ? -1 : 1) * 26 * q } : { dy }; } }); }
function hideWord(c, t) { say.hide.draw(c, at.hide.x, at.hide.y, { color: INK, each: (g) => { const k = spring(t - T.word - g.i * 0.055, { duration: 0.5, bounce: 0.16 }), p = t - T.sit - Math.abs(g.i - 1) * 0.03; return { dy: 860 * (1 - k) + (p > 0 ? (g.i === 1 ? 34 : 8) * Math.exp(-8 * p) * Math.sin(20 * p) : 0) }; } }); }

function room(s, t, from) { // the dot fills the frame, then the whole room goes back down the plughole
  const open = during(t, T.fill, 0.36, ease.camera), shut = during(t, T.suck, T.stop - T.suck, ease.handoff), big = cover(from.x, from.y, W, H) + 30;
  const r = shut > 0 ? mix(big, at.end1.r, shut) : mix(64 * (from.scale ?? 1), big, open), x = mix(from.x, at.end1.x, shut), y = mix(from.y, at.end1.y, shut);
  s.paint((c) => {
    if (shut > 0) say.stop.draw(c, at.stop.x, at.stop.y, { color: INK }); dot(c, x, y, r).fillStyle = HOT; c.fill(); c.save(); c.clip();
    const z = (1 + 0.05 * (t - T.fill)) * mix(1, 0.05, shut ** 1.6), cx = mix(960, at.end1.x, shut), cy = mix(540, at.end1.y, shut); c.translate(cx, cy); c.scale(z, z);
    say.fill.draw(c, -say.room.w / 2, -34, { color: INK }); say.room.draw(c, -say.room.w / 2, 336, { color: INK }); c.restore();
  });
}
