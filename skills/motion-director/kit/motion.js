// motion.js: how things move, as plain functions of time. No dependencies. Works in a browser and in Node.
//
// Every function here answers one question: "where is it at time t?" Nothing remembers the last frame, so any
// frame can be drawn on its own, in any order, twice, and it always comes out the same. That is what makes
// renders repeatable and real motion blur possible. Times are seconds. t = 0 is the start of the film.
//
//   import { track, edges, beats, spring } from "./motion.js"
//   const x = track([[0, 200], [1.0, 960, { duration: 0.6, bounce: 0.2 }]]);
//   x(1.3)  // where it is at 1.3 s

// ---------- small tools ----------
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mix = (a, b, k) => a + (b - a) * k;
/** Moves x from the range a..b to the range c..d. Stops at the ends unless `free` is true. */
export const remap = (x, a, b, c = 0, d = 1, free = false) => {
  const k = (x - a) / (b - a);
  return mix(c, d, free ? k : clamp(k));
};
/** Zoom between two sizes at a constant feeling of speed. A plain mix rushes at the small end. */
export const zoom = (a, b, k) => a * (b / a) ** k;

// ---------- easing ----------
export function bezier(x1, y1, x2, y2) {
  const c = (a, b, s) => 3 * (1 - s) ** 2 * s * a + 3 * (1 - s) * s * s * b + s ** 3;
  return (k) => {
    if (k <= 0) return 0;
    if (k >= 1) return 1;
    let lo = 0, hi = 1, s = k;
    for (let i = 0; i < 40; i++) { const x = c(x1, x2, s); if (Math.abs(x - k) < 1e-7) break; x < k ? (lo = s) : (hi = s); s = (lo + hi) / 2; }
    return c(y1, y2, s);
  };
}
/** Speeds up during the first part `a`, keeps its speed, brakes during the last part `b`. Other curves creep up on
 *  their end for ever. This one really stops, so a number, a shape and a sound can stop on the same frame. */
export const travel = (a = 0.2, b = 0.2) => { const v = 1 / (1 - (a + b) / 2); return (k) => ((k = clamp(k)), k < a ? (v * k * k) / (2 * a) : k <= 1 - b ? v * (k - a / 2) : 1 - (v * (1 - k) ** 2) / (2 * b)); };
/** One family per kind of move, for the whole film. Things arrive with `enter`, leave with `exit`, the camera
 *  travels with `camera`, and the last move before a cut accelerates into it with `handoff`. */
export const ease = {
  enter: bezier(0.16, 1, 0.3, 1),       // arrives fast, settles slowly
  exit: bezier(0.55, 0, 1, 0.45),       // gets out of the way
  camera: bezier(0.65, 0, 0.35, 1),     // starts and stops gently
  handoff: bezier(0.7, 0, 1, 0.6),      // still speeding up when the cut comes
  slide: travel(0.16, 0.84),            // pushed, then slides to a real stop: counters, bars, things on a table
  cruise: travel(0.18, 0.18),           // sets off, travels evenly, stops: a line drawn through the years
  linear: (k) => clamp(k),              // for clocks, conveyor belts and slow drifts only
};
/** Progress 0 to 1 of a move that starts at `start` and lasts `duration`. */
export const during = (t, start, duration, curve = ease.enter) => curve(clamp((t - start) / duration));

// ---------- springs ----------
/** A spring that starts at 0 when t = 0 and comes to rest at 1.
 *  duration: how long it feels (seconds). bounce: 0 = none, 0.15 = alive, 0.3 = playful, 0.5 = silly.
 *  velocity: speed it already has, in lengths of the move per second. */
export function spring(t, { duration = 0.5, bounce = 0, velocity = 0 } = {}) {
  if (t <= 0) return 0;
  const w = (2 * Math.PI) / duration, z = clamp(1 - bounce, 0.05, 1);
  if (z >= 0.9999) return 1 - Math.exp(-w * t) * (1 + (w - velocity) * t);
  const d = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * t) * (Math.cos(d * t) + ((z * w - velocity) / d) * Math.sin(d * t));
}

/** A value that visits several places. Keys are [time, value, spring options]. Each new key bends the path from
 *  wherever it is, at whatever speed it has, so moves can overlap and interrupt each other without a jerk.
 *    const y = track([[0, 0], [0.8, 300, { bounce: 0.2 }], [1.0, 120]]);  y(0.95) */
export function track(keys, defaults = {}) {
  const k = [...keys].sort((a, b) => a[0] - b[0]);
  return (t) => {
    let v = k[0][1];
    for (let i = 1; i < k.length && k[i][0] < t; i++) v += (k[i][1] - k[i - 1][1]) * spring(t - k[i][0], { ...defaults, ...k[i][2] });
    return v;
  };
}

/** The two ends of something that stretches as it travels: the front end leaves first, the back end catches up.
 *  Returns { a, b } (left and right, or top and bottom) around the tracked middle. `size` can be a number or a
 *  function of time. This one trick makes pills, cursors, highlights and underlines feel physical. */
export function edges(keys, size, { lead = 0.32, trail = 0.62, bounce = 0.12 } = {}) {
  const k = [...keys].sort((a, b) => a[0] - b[0]);
  const end = (t, side) => {
    let v = k[0][1];
    for (let i = 1; i < k.length && k[i][0] < t; i++) {
      const by = k[i][1] - k[i - 1][1], front = by > 0 === side > 0;
      v += by * spring(t - k[i][0], { duration: front ? lead : trail, bounce, ...k[i][2] });
    }
    return v;
  };
  return (t) => {
    const half = (typeof size === "function" ? size(t) : size) / 2;
    const a = end(t, -1) - half, b = end(t, 1) + half;
    return { a: Math.min(a, b), b: Math.max(a, b), mid: (a + b) / 2, len: Math.abs(b - a) };
  };
}

/** Speed of any function of time at t, per second. Use it to lean, stretch or blur with the movement. */
export const speed = (f, t, h = 1 / 480) => (f(t + h) - f(t - h)) / (2 * h);
/** The same function, late. A tail, a shadow or a caption that follows with `after(f, 0.08)`. */
export const after = (f, delay) => (t) => f(t - delay);

/** Keeps the area the same while something is squashed or stretched. k > 0 stretches along the move, k < 0
 *  squashes. Returns { along, across } scales. */
export const squash = (k) => { const s = Math.exp(clamp(k, -1.2, 1.2)); return { along: s, across: 1 / s }; };

/** Something dropped from `height`, with real gravity: it speeds up as it falls and every bounce is lower.
 *  fall: seconds the first drop takes. keep: how much height survives each bounce (0 to 0.8).
 *  Returns { up, hits, since, force }: height above the floor, landings so far, seconds since the last landing,
 *  and how hard that landing was (1 = the first). Feed `since` and `force` to a squash. */
export function drop(t, { height = 1, fall = 0.4, keep = 0.35, hits: most = 6 } = {}) {
  if (t <= 0) return { up: height, hits: 0, since: Infinity, force: 0 };
  if (t < fall) return { up: height * (1 - (t / fall) ** 2), hits: 0, since: Infinity, force: 0 };
  let at = fall, h = height * keep, n = 1, force = 1;
  while (n < most) {
    const air = 2 * fall * Math.sqrt(h / height);
    if (t < at + air) { const k = (t - at) / air; return { up: 4 * h * k * (1 - k), hits: n, since: t - at, force }; }
    at += air; h *= keep; force *= Math.sqrt(keep); n++;
  }
  return { up: 0, hits: n, since: t - at, force };
}

/** A point on a curved path. Hands, eyes and thrown things travel in arcs; only machines travel in straight lines. */
export const arc = ([x0, y0], [x1, y1], k, lift = 0.2) => {
  const h = lift * Math.hypot(x1 - x0, y1 - y0) * 4 * k * (1 - k);
  return [mix(x0, x1, k), mix(y0, y1, k) - h];
};

// ---------- groups ----------
/** Start delay for item i of n. from: "start", "end", "center", "edges", or a function of i giving a distance.
 *  step: seconds between neighbours. most: the whole group is squeezed to fit in this many seconds. */
export function stagger(i, n, { step = 0.05, from = "start", most = 0.6 } = {}) {
  const far = { start: (j) => j, end: (j) => n - 1 - j, center: (j) => Math.abs(j - (n - 1) / 2), edges: (j) => (n - 1) / 2 - Math.abs(j - (n - 1) / 2) };
  const d = typeof from === "function" ? from : far[from];
  let top = 0;
  for (let j = 0; j < n; j++) top = Math.max(top, d(j));
  return d(i) * (top ? Math.min(step, most / top) : 0);
}

// ---------- rhythm and reading ----------
/** A musical clock. beats(120).at(4) is the time of beat 4. Put events on these times, not on rounded frames. */
export function beats(bpm, offset = 0) {
  const s = 60 / bpm;
  return { s, at: (beat) => offset + beat * s, bar: (bar, beat = 0, per = 4) => offset + (bar * per + beat) * s,
    near: (t, part = 1) => offset + Math.round((t - offset) / (s * part)) * s * part, pulse: (t, fade = 0.35) => Math.exp(-(((t - offset) % s) + s) % s / fade) };
}
/** Seconds a viewer needs for a text they have not seen before: notice it, then read it. */
export const readTime = (text, { perSecond = 15, notice = 0.4 } = {}) => notice + text.trim().length / perSecond;
/** When each word lands if someone says the line aloud. Use real word times from a recording when you have them.
 *  Returns [{ word, at, until }]. */
export function speak(text, { start = 0, perSecond = 2.7 } = {}) {
  const words = text.trim().split(/\s+/), weight = (w) => 0.55 + 0.09 * w.replace(/\W/g, "").length;
  const pause = (w) => (/[.!?]$/.test(w) ? 0.9 : /[,;:]$/.test(w) ? 0.45 : 0);
  let t = start;
  return words.map((word) => { const at = t; t += weight(word) / perSecond; const until = t; t += pause(word) / perSecond; return { word, at, until }; });
}

// ---------- chance that never changes ----------
/** A number from 0 to 1 that is always the same for the same i and seed. Use it instead of Math.random. */
export const hash = (i, seed = 0) => { let h = Math.imul((i | 0) ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul((seed | 0) + 0x27d4eb2f, 0xc2b2ae35); h = Math.imul(h ^ (h >>> 15), 0x2c1b3c6d); h = Math.imul(h ^ (h >>> 12), 0x297a2d39); return ((h ^ (h >>> 15)) >>> 0) / 4294967296; };
/** Smooth wandering between -1 and 1: a hand-held camera, a flame, something breathing. */
export const wander = (t, seed = 0) => { const i = Math.floor(t), f = t - i, s = f * f * f * (f * (f * 6 - 15) + 10); return mix(hash(i, seed), hash(i + 1, seed), s) * 2 - 1; };

// ---------- the frame ----------
/** Radius a circle at (x, y) needs to cover a w by h frame: the distance to the farthest corner. */
export const cover = (x, y, w, h) => Math.hypot(Math.max(x, w - x), Math.max(y, h - y));

// ---------- colour ----------
const hex = (c) => { const s = c.replace("#", ""), f = s.length < 6 ? [...s].map((x) => x + x).join("") : s; return [0, 2, 4].map((i) => parseInt(f.slice(i, i + 2), 16) / 255); };
const lin = (v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4), gam = (v) => (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055);
const lab = (c) => { const [r, g, b] = hex(c).map(lin), l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b), m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b), s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b); return [0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s, 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s]; };
const unlab = ([L, a, b]) => { const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3; return [4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s].map((v) => Math.round(clamp(gam(clamp(v))) * 255)); };
/** Mixes two #rrggbb colours the way eyes expect, without the grey dip of a plain mix. */
export const mixColor = (a, b, k) => { if (k <= 0) return a; if (k >= 1) return b; const p = lab(a), q = lab(b); return "#" + unlab(p.map((v, i) => mix(v, q[i], k))).map((v) => v.toString(16).padStart(2, "0")).join(""); };
/** Contrast between two colours, 1 to 21. Text needs 4.5, or 3 when it is large. */
export const contrast = (a, b) => { const y = (c) => { const [r, g, bl] = hex(c).map(lin); return 0.2126 * r + 0.7152 * g + 0.0722 * bl; }, p = y(a), q = y(b); return (Math.max(p, q) + 0.05) / (Math.min(p, q) + 0.05); };

// ---------- numbers ----------
/** 1284.6 to "1,285". Give a counter a fixed-width font and it stops shaking. */
export const count = (v, digits = 0) => v.toFixed(digits).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
