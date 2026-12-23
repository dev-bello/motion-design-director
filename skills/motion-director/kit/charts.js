// charts.js: charts for film. Each one is a function of time, like everything else in the kit.
//
//   import { bars, line, hundred, slope, areas, map, number, look } from "/kit/charts.js";
//   const L = look("#101014", "#FF5A1F", "Inter");             // the ground, the one accent colour, the typeface
//   const sales = bars({ box: [200, 260, 1300, 560], data: [["Lagos", 41], ["Accra", 22], ["Nairobi", 18]], hot: "Lagos", unit: "%", start: 1, look: L });
//   film({ cues: [...sales.cues], draw(s, t) { s.paint((c) => sales.draw(c, t)); } });
//
// Every chart has:  draw(c, t)       paints it at time t
//                   spot(name, t)    where that thing is, to send the camera, a finger or the next scene there
//                   lands            [{ at, what }]: the moments when something stops
//                   cues             a quiet sound for each of those moments, for film({ cues })
//                   done             when everything has arrived. Give people time to read after it
//
// What they do for you, so that nobody is misled: bars start at zero. Nothing swings past its value. Number, shape
// and sound stop on the same frame. Circles grow by area. When a scale changes, you see it change. One thing is
// coloured and the rest is grey, and words never wear the accent colour.
// `hot` is that one thing. It turns to the accent only after the others have arrived: colour is an event.
import { dot, type } from "./stage.js";
import { clamp, contrast, count, during, ease, hash, mix, mixColor, remap, spring } from "./motion.js";

// ---------- colours and words ----------
/** All colours of a chart from three choices. soft (words) and quiet (bars) always keep enough contrast with the ground. */
export function look(ground = "#101014", accent = "#FF5A1F", family = "system-ui, sans-serif") {
  const pole = contrast(ground, "#FFFFFF") > contrast(ground, "#000000") ? "#FFFFFF" : "#000000";
  const step = (least) => { for (let k = 0.04; k < 1; k += 0.02) { const c = mixColor(ground, pole, k); if (contrast(c, ground) >= least) return c; } return pole; };
  if (contrast(accent, ground) < 3) console.warn(`The accent ${accent} is hard to see on ${ground} (contrast ${contrast(accent, ground).toFixed(1)}, it needs 3).`);
  return { ground, accent, family, ink: mixColor(ground, pole, 0.94), soft: step(5), quiet: step(2.4), faint: step(1.35) };
}
const made = new Map();
function words(text, size, L, weight = 600, tabular = false) {
  const key = `${text}|${size}|${weight}|${L.family}|${tabular}`; let w = made.get(key);
  if (!w) { made.set(key, (w = type(text, { size, weight, family: L.family, tracking: size > 90 ? -0.035 : -0.015, tabular }))); if (made.size > 800) made.delete(made.keys().next().value); }
  return w;
}
const comes = (t, at, long = 0.42) => clamp(spring(t - at, { duration: long })), goes = (t, at) => 1 - during(t, at, 0.22, ease.exit);
const digitsOf = (v) => (String(v).split(".")[1] ?? "").length, tick = (c, t) => c.now ?? t;      // digits change between frames, never within one
const say = (c, w, x, y, k, color, alpha = 1) => k * alpha > 0.002 && w.draw(c, x, y + w.size * 0.35 * (1 - k), { color, alpha: k * alpha });
/** Pushes labels apart just enough to read them. tall: their height, one number or one for each. Returns the new middles in the same order. */
function apart(ys, tall, low = -Infinity, high = Infinity) {
  const o = ys.map((y, i) => ({ y, i, h: tall[i] ?? tall })).sort((a, b) => a.y - b.y);
  for (let n = 0; n < 60; n++) for (let i = 1; i < o.length; i++) { const d = (o[i].h + o[i - 1].h) / 2 - (o[i].y - o[i - 1].y); if (d > 0.01) { o[i].y += d / 2; o[i - 1].y -= d / 2; } }
  const over = Math.max(0, (o.at(-1)?.y ?? 0) - high), under = Math.max(0, low - (o[0]?.y ?? 0)); const out = [];
  for (const p of o) out[p.i] = p.y - over + under;
  return out;
}

// ---------- one number ----------
/** Counts and stops dead on its value. The unit stays where it is while the digits grow to the left of it. */
export function number({ value, from = 0, start = 0, count: long = 1.2, x = 0, y = 0, size = 260, prefix = "", unit = "", digits = digitsOf(value), align = "left", weight = 700, look: L = look(), leave = Infinity }) {
  const show = (v) => prefix + count(v, digits), done = start + long, at = (t) => mix(from, value, ease.slide((t - start) / long));
  return { done, lands: [{ at: done, what: show(value) + unit }], cues: [{ at: done, file: "land-soft-*", gain: -5 }], value: at, spot: () => ({ x, y }),
    draw(c, t, { alpha = 1 } = {}) {
      const now = tick(c, t), k = comes(t, start - 0.1) * goes(t, leave), all = words(show(value), size, L, weight, true), u = unit && words(unit, size * (unit.length > 1 ? 0.42 : 0.7), L, weight), gap = u ? size * (unit.length > 1 ? 0.13 : 0.03) : 0;
      const left = x - (all.w + gap + (u ? u.w : 0)) * { left: 0, center: 0.5, right: 1 }[align], n = now >= done ? all : words(show(at(now)), size, L, weight, true);
      say(c, n, left + all.w - n.w, y, k, L.ink, alpha); if (u) say(c, u, left + all.w + gap, y, k, L.ink, alpha);
    } };
}

// ---------- bars ----------
/** data: [[name, value], ...]. upright: columns instead of rows. point: when `hot` lights up (default: just after the last bar has landed). */
export function bars({ box: [x, y, w, h], data, hot, start = 0, step = 0.08, grow = 0.85, point, unit = "", prefix = "", digits = Math.max(...data.map((d) => digitsOf(d[1]))), upright = false, sorted = true, top, size, look: L = look(), leave = Infinity }) {
  if (data.some((d) => !(d[1] >= 0))) throw new Error("bars() needs values of zero and up. For values below zero use line().");
  const rows = sorted ? [...data].sort((a, b) => b[1] - a[1]) : data, n = rows.length, most = top ?? Math.max(...rows.map((d) => d[1])), slot = (upright ? w : h) / n;
  const px = size ?? clamp(slot * (upright ? 0.2 : 0.4), 30, 64), thick = Math.min(slot * 0.52, upright ? 150 : 72), show = (v) => prefix + count(v, digits) + unit;
  const born = (i) => start + 0.3 + i * step, last = born(n - 1) + grow, lit = hot == null ? Infinity : (point ?? last + 0.25), done = hot == null ? last : Math.max(last, lit + 0.25);
  let P;                                                            // measured at the first use, when the fonts are there
  const plan = () => (P ??= (() => { const names = rows.map((d) => words(String(d[0]), px, L)), full = rows.map((d) => words(show(d[1]), px, L, 700, true)), side = Math.max(...names.map((q) => q.w)), tip = Math.max(...full.map((q) => q.w));
    return upright ? { names, full, base: y + h - px * 1.7, long: h - px * 3.4 } : { names, full, base: x + side + px * 0.6, long: w - side - tip - px * 1.1 }; })());
  const reach = (i, t) => (rows[i][1] / most) * ease.slide((t - born(i)) / grow), middle = (i) => (upright ? x : y) + slot * (i + 0.5);
  return { done, lands: rows.map((d, i) => ({ at: born(i) + grow, what: d[0] })).concat(hot == null ? [] : [{ at: lit, what: "the point" }]),
    cues: rows.map((_, i) => ({ at: born(i) + grow, file: "tick-*", gain: -12 })).concat(hot == null ? [] : [{ at: lit, file: "land-soft-*", gain: -4 }]),
    spot(name, t = Infinity) { const { base, long } = plan(), i = rows.findIndex((d) => d[0] === name), r = reach(i, t) * long; return upright ? { x: middle(i), y: base - r } : { x: base + r, y: middle(i) }; },
    draw(c, t, { alpha = 1 } = {}) {
      const { names, full, base, long } = plan(), out = goes(t, leave) * alpha, turn = during(t, lit, 0.25, ease.camera), now = tick(c, t), first = comes(t, start, 0.5); if (out <= 0) return;
      c.save(); c.globalAlpha *= out; c.fillStyle = L.faint;
      if (upright) c.fillRect(x + (w / 2) * (1 - first), base, w * first, 3); else c.fillRect(base - 3, y, 3, h * first);
      rows.forEach((d, i) => {
        const me = d[0] === hot, m = middle(i), r = reach(i, t) * long, k = comes(t, start + 0.08 + i * step), corner = Math.min(10, thick * 0.2, r), color = me ? L.ink : mixColor(L.ink, L.soft, turn);
        c.fillStyle = me ? mixColor(L.quiet, L.accent, turn) : L.quiet; c.beginPath(); upright ? c.roundRect(m - thick / 2, base - r, thick, r, [corner, corner, 0, 0]) : c.roundRect(base, m - thick / 2, r, thick, [0, corner, corner, 0]); c.fill();
        const v = now >= born(i) + grow ? full[i] : words(show(d[1] * ease.slide((now - born(i)) / grow)), px, L, 700, true), seen = comes(t, born(i), 0.3);
        if (upright) { say(c, names[i], m - names[i].w / 2, base + px * 1.35, k, color); say(c, v, m - v.w / 2, base - r - px * 0.45, seen, color); }
        else { say(c, names[i], base - px * 0.6 - names[i].w, m + names[i].cap / 2, k, color); say(c, v, base + r + px * 0.45, m + v.cap / 2, seen, color); }
      });
      c.restore();
    } };
}

// ---------- a line through time ----------
/** series: [[x, value], ...] for one line, or { name: [[x, value], ...], ... } for several. x: years, or any numbers.
 *  top: "open" lets the scale open while the line grows, so that people see yesterday's mountain become a bump. Or a
 *  number, or a function of time. first: the top of the scale at the beginning. pace: (t) => x, to follow a voice. */
export function line({ box: [x, y, w, h], series, hot, start = 0, draw: long = 3, top = "open", first, floor = 0, unit = "", prefix = "", digits, label = (v) => String(Math.round(v)), pace, area = true, lines = 3, size = 46, look: L = look(), leave = Infinity }) {
  const all = Object.fromEntries(Object.entries(Array.isArray(series) ? { "": series } : series).map(([k, v]) => [k, [...v].sort((a, b) => a[0] - b[0])])), names = Object.keys(all), main = hot ?? names.at(-1);
  if (!all[main]) throw new Error(`There is no line called "${main}". There are: ${names.join(", ")}`);
  const x0 = Math.min(...names.map((n) => all[n][0][0])), x1 = Math.max(...names.map((n) => all[n].at(-1)[0])), done = start + long, ends = names.map((n) => all[n].at(-1)[1]), d = digits ?? (Math.max(...ends) >= 100 ? 0 : Math.min(1, Math.max(...ends.map(digitsOf)))), show = (v) => prefix + count(v, d) + unit;
  const pen = (t) => (pace ? clamp(pace(t), x0, x1) : mix(x0, x1, ease.cruise((t - start) / long)));
  const value = (n, X) => { const p = all[n]; let i = 1; while (i < p.length - 1 && p[i][0] < X) i++; return p.length < 2 ? p[0][1] : remap(X, p[i - 1][0], p[i][0], p[i - 1][1], p[i][1]); };
  const peak = (X) => { let m = -Infinity; for (const n of names) { for (const p of all[n]) { if (p[0] > X) break; if (p[1] > m) m = p[1]; } if (all[n][0][0] <= X) m = Math.max(m, value(n, X)); } return m; };
  const early = first ?? floor + (peak(mix(x0, x1, 0.4)) - floor) / 0.8;
  const topAt = (t) => { if (typeof top === "function") return top(t); if (top !== "open") return top; let sum = 0, by = 0; for (let i = -4; i <= 6; i++) { const g = 7 - Math.abs(i); sum += g * Math.max(early, floor + (peak(pen(t + i * 0.05)) - floor) / 0.8); by += g; } return sum / by; };
  const room = () => (P ??= Math.max(...names.map((n, i) => Math.max(words(show(ends[i]), size * (n === main ? 1.5 : 1), L, 700, true).w, n ? words(n, size * 0.8, L).w : 0))) + size * 0.9), X = (v) => x + ((v - x0) / (x1 - x0)) * (w - room()), Y = (v, T) => y + h - ((v - floor) / (T - floor)) * h; let P;
  return { done, lands: [{ at: done, what: main || show(ends[0]) }], cues: [{ at: done, file: "rise-long", gain: -16 }, { at: done, file: "land-soft-*", gain: -4 }], pen, top: topAt,
    spot(name = main, t = Infinity) { const v = pen(Math.min(t, done)); return { x: X(v), y: Y(value(name, v), topAt(Math.min(t, done + 1))) }; },
    draw(c, t, { alpha = 1 } = {}) {
      const out = goes(t, leave) * alpha, T = topAt(t), here = pen(t), born = comes(t, start - 0.15, 0.4), small = Math.max(28, size * 0.66), right = x + w - room(); if (out <= 0 || t < start - 0.4) return;
      c.save(); c.globalAlpha *= out; c.lineJoin = c.lineCap = "round";
      // the scale, in steps of 1, 2, 5, 10, 20, 50 ... One step at a time, handing over to the next as the scale opens
      const steps = [1, 2, 5].map(Math.log10), ideal = Math.log10((T - floor) / lines), seen = new Map(), nth = (j) => Math.floor(j / 3) + steps[((j % 3) + 3) % 3], j0 = Math.floor(ideal * 3);
      for (let j = j0 - 2; j <= j0 + 3; j++) { const lo = nth(j - 1), mid = nth(j), hi = nth(j + 1), far = ideal < mid ? (mid - ideal) / (mid - lo) : (ideal - mid) / (hi - mid), a = clamp((0.62 - far) / 0.24), s = 10 ** mid; if (a > 0) for (let v = Math.ceil(floor / s) * s; v <= T * 1.0001; v += s) { const key = v.toPrecision(6); if (Math.abs(v - floor) > 1e-9) seen.set(key, { v, a: Math.max(a, seen.get(key)?.a ?? 0), d: Math.max(0, -Math.floor(mid + 1e-9)) }); } }
      for (const { v, a, d: places } of seen.values()) { const yy = Y(v, T); c.globalAlpha = out * a * born * clamp((yy - y + 6) / 40); c.fillStyle = L.faint; c.fillRect(x, yy - 1, right - x, 2); words(prefix + count(v, places), small, L, 500, true).draw(c, x, yy - 12, { color: L.soft }); }
      c.globalAlpha = out; c.fillStyle = L.faint; c.fillRect(x, y + h - 1, (right - x) * born, 3); if (floor) words(prefix + count(floor, d), small, L, 500, true).draw(c, x, y + h - 14, { color: L.soft, alpha: born });
      const order = names.filter((n) => n !== main).concat(main), marks = order.map((n) => { const end = Math.min(here, all[n].at(-1)[0]); return { n, end, y: Y(value(n, end), T), on: all[n][0][0] <= here }; }), free = apart(marks.map((m) => m.y), marks.map((m) => size * (m.n ? (m.n === main ? 2.5 : 2.1) : 1.6)), y + size, y + h - size * 0.6);
      marks.forEach(({ n, end, y: yy, on }, i) => {
        if (!on) return; const me = n === main, color = me ? L.accent : L.quiet, px = X(end);
        const trace = () => { c.beginPath(); all[n].forEach((p, j) => { if (p[0] < end) c[j ? "lineTo" : "moveTo"](X(p[0]), Y(p[1], T)); }); end > all[n][0][0] ? c.lineTo(px, yy) : c.moveTo(px, yy); };
        if (me && area) { trace(); c.lineTo(px, y + h); c.lineTo(X(all[n][0][0]), y + h); c.globalAlpha = out * 0.13; c.fillStyle = L.accent; c.fill(); c.globalAlpha = out; }
        trace(); c.strokeStyle = color; c.lineWidth = me ? 9 : 6; c.stroke();
        dot(c, px, yy, (me ? 21 : 15) * born).fillStyle = L.ground; c.fill(); dot(c, px, yy, (me ? 15 : 10) * born).fillStyle = color; c.fill();
        const now = tick(c, t), v = words(show(now >= done ? value(n, end) : value(n, Math.min(pen(now), all[n].at(-1)[0]))), size * (me ? 1.5 : 1), L, 700, true), lx = px + size * 0.75, ly = free[i] + v.cap / 2 - (n ? size * 0.5 : 0);
        say(c, v, lx, ly, born, me ? L.ink : L.soft); if (n) say(c, words(n, size * 0.8, L, 500), lx, ly + size * 0.95, born, me ? L.ink : L.soft);
      });
      const nowX = words(label(pen(tick(c, t))), small, L, 600, true), startX = words(label(x0), small, L, 600, true), under = y + h + small * 1.5, px = X(here), near = clamp((px - x - startX.w * 1.4) / 40);
      say(c, startX, x, under, born * near, L.soft); say(c, nowX, clamp(px - nowX.w / 2, x, x + w - nowX.w), under, born, L.ink); c.restore();
    } };
}

// ---------- so many of a hundred ----------
/** Whole things people can count. shape: "dot" or "person". Give each cell its own way in with `from: (i) => ({ x, y })`, for example out of a crowd or a map. */
export function hundred({ box: [x, y, w, h], value, of = 100, cols = 10, start = 0, point, count: long = 1.1, shape = "dot", from, look: L = look(), leave = Infinity }) {
  const n = Math.round(value), r = Math.ceil(of / cols), cell = Math.min(w / cols, h / r), R = cell * 0.34, left = x + (w - cell * cols) / 2, up = y + (h - cell * r) / 2, home = (i) => ({ x: left + cell * ((i % cols) + 0.5), y: up + cell * (Math.floor(i / cols) + 0.5), r: R });
  if (Math.abs(value - n) > 1e-6) console.warn(`${value} is drawn as ${n} whole ones. Say "about ${n}".`);
  const born = (i) => start + ((i % cols) + Math.floor(i / cols)) * 0.022 + hash(i, 3) * 0.05, lit = point ?? start + 1.1, done = lit + long;
  let order = null;                                                 // the time each one lights: the inverse of the counter, so the number and the lights agree
  const when = (i) => (order ??= Array.from({ length: n }, (_, j) => { let a = 0, b = 1; for (let k = 0; k < 24; k++) { const m = (a + b) / 2; ease.slide(m) * n < j + 1 - 1e-4 ? (a = m) : (b = m); } return lit + b * long; }))[i];
  return { done, lands: [{ at: done, what: `${n} of ${of}` }], cues: [{ at: done, file: "land-soft-*", gain: -5 }], spot: (i) => home(i), cells: Array.from({ length: of }, (_, i) => home(i)), lit: (i, t) => (i < n ? comes(t, when(i) - 0.04, 0.2) : 0), counted: (t) => { let k = 0; while (k < n && when(k) <= t + 1e-6) k++; return k; },
    draw(c, t, { alpha = 1 } = {}) {
      c.save(); c.globalAlpha *= goes(t, leave) * alpha;
      for (let i = 0; i < of; i++) {
        const k = spring(t - born(i), { duration: 0.42, bounce: from ? 0 : 0.18 }); if (k <= 0.001) continue; const p = home(i), q = from?.(i), on = i < n ? comes(t, when(i) - 0.04, 0.2) : 0, px = q ? mix(q.x, p.x, k) : p.x, py = q ? mix(q.y, p.y, k) : p.y, s = R * (q ? 1 : k) * (1 + 0.16 * Math.sin(Math.PI * clamp(on)));
        c.fillStyle = mixColor(L.quiet, L.accent, on);
        if (shape === "person") { dot(c, px, py - s * 0.72, s * 0.42); c.fill(); c.beginPath(); c.roundRect(px - s * 0.62, py - s * 0.18, s * 1.24, s * 1.3, [s * 0.6, s * 0.6, s * 0.2, s * 0.2]); c.fill(); } else { dot(c, px, py, s); c.fill(); }
      }
      c.restore();
    } };
}

// ---------- before and after ----------
/** data: [[name, before, after], ...]. heads: what the two sides are called, such as ["2010", "2024"]. */
export function slope({ box: [x, y, w, h], data, hot, heads = ["before", "after"], start = 0, step = 0.06, grow = 0.9, point, unit = "", prefix = "", digits = Math.max(...data.flatMap((d) => [digitsOf(d[1]), digitsOf(d[2])])), size = 44, look: L = look(), leave = Infinity }) {
  const show = (v) => prefix + count(v, digits) + unit, every = data.flatMap((d) => [d[1], d[2]]), lo = Math.min(...every), hi = Math.max(...every), up = y + size * 2.2, Y = (v) => y + h - size * 0.6 - ((v - lo) / (hi - lo || 1)) * (h - size * 2.8 - size * 0.6);
  const born = (i) => start + 0.5 + i * step, last = born(data.length - 1) + grow, lit = hot == null ? Infinity : (point ?? last + 0.2), done = hot == null ? last : lit + 0.25; let P;
  const plan = () => (P ??= (() => { const names = data.map((d) => words(String(d[0]), size, L)), a = data.map((d) => words(show(d[1]), size, L, 700, true)), b = data.map((d) => words(show(d[2]), size, L, 700, true)), x0 = x + Math.max(...names.map((q, i) => q.w + a[i].w)) + size * 1.3, x1 = x + w - Math.max(...b.map((q) => q.w)) - size * 0.8;
    return { names, a, b, x0, x1, ya: apart(data.map((d) => Y(d[1])), size * 1.15, up, y + h), yb: apart(data.map((d) => Y(d[2])), size * 1.15, up, y + h) }; })());
  return { done, lands: data.map((d, i) => ({ at: born(i) + grow, what: d[0] })).concat(hot == null ? [] : [{ at: lit, what: "the point" }]), cues: [{ at: last, file: "tick-*", gain: -10 }, ...(hot == null ? [] : [{ at: lit, file: "land-soft-*", gain: -4 }])],
    spot(name, t = Infinity) { const { x0, x1 } = plan(), i = data.findIndex((d) => d[0] === name), k = ease.slide((t - born(i)) / grow); return { x: mix(x0, x1, k), y: mix(Y(data[i][1]), Y(data[i][2]), k) }; },
    draw(c, t, { alpha = 1 } = {}) {
      const { names, a, b, x0, x1, ya, yb } = plan(), first = comes(t, start, 0.5), turn = during(t, lit, 0.25, ease.camera), now = tick(c, t); c.save(); c.globalAlpha *= goes(t, leave) * alpha; c.lineCap = "round";
      [x0, x1].forEach((px, j) => { c.fillStyle = L.faint; c.fillRect(px - 1.5, up - size * 0.6, 3, (y + h - up + size * 0.6) * first); const q = words(heads[j], size, L, 600); say(c, q, px - q.w / 2, y + size, first, L.soft); });
      const order = data.map((_, i) => i).sort((i, j) => (data[i][0] === hot) - (data[j][0] === hot));
      for (const i of order) {
        const d = data[i], me = d[0] === hot, k = ease.slide((t - born(i)) / grow), on = comes(t, start + 0.15 + i * step), text = me ? L.ink : mixColor(L.ink, L.soft, turn), color = me ? mixColor(L.quiet, L.accent, turn) : L.quiet, y0 = Y(d[1]), px = mix(x0, x1, k), py = mix(y0, Y(d[2]), k);
        say(c, names[i], x0 - size * 0.8 - a[i].w - size * 0.5 - names[i].w, ya[i] + names[i].cap / 2, on, text); say(c, a[i], x0 - size * 0.8 - a[i].w, ya[i] + a[i].cap / 2, on, text);
        c.strokeStyle = color; c.lineWidth = me ? 9 : 6; if (k > 0) { c.beginPath(); c.moveTo(x0, y0); c.lineTo(px, py); c.stroke(); }
        for (const [qx, qy, s] of [[x0, y0, on], [px, py, k > 0 ? 1 : 0]]) { dot(c, qx, qy, 17 * s).fillStyle = L.ground; c.fill(); dot(c, qx, qy, 12 * s).fillStyle = color; c.fill(); }
        if (k > 0.75) say(c, now >= born(i) + grow ? b[i] : words(show(mix(d[1], d[2], ease.slide((now - born(i)) / grow))), size, L, 700, true), x1 + size * 0.7, yb[i] + b[i].cap / 2, comes(t, born(i) + grow * 0.6, 0.3), text);
      }
      c.restore();
    } };
}

// ---------- sizes side by side ----------
/** Circles whose AREA is the value, on one floor. Twice the value is 1.41 times the width. */
export function areas({ box: [x, y, w, h], data, hot, start = 0, step = 0.3, grow = 0.9, point, unit = "", prefix = "", digits = Math.max(...data.map((d) => digitsOf(d[1]))), size = 48, look: L = look(), leave = Infinity }) {
  const roots = data.map((d) => Math.sqrt(d[1])), gap = size * 1.6, room = h - size * 3.4, R = Math.min(room / 2 / Math.max(...roots), (w - gap * (data.length - 1)) / 2 / roots.reduce((a, b) => a + b)), rs = roots.map((q) => q * R), wide = rs.reduce((a, b) => a + 2 * b, 0) + gap * (data.length - 1), floor = y + h - size * 1.9, show = (v) => prefix + count(v, digits) + unit;
  let at = x + (w - wide) / 2; const mid = rs.map((r) => { const m = at + r; at += 2 * r + gap; return m; }), born = (i) => start + i * step, last = born(data.length - 1) + grow, lit = hot == null ? Infinity : (point ?? last + 0.2);
  return { done: Math.max(last, hot == null ? 0 : lit + 0.25), lands: data.map((d, i) => ({ at: born(i) + grow, what: d[0] })), cues: data.map((d, i) => ({ at: born(i) + grow, file: "land-soft-*", gain: -6 })), spot: (name) => { const i = data.findIndex((d) => d[0] === name); return { x: mid[i], y: floor - rs[i], r: rs[i] }; },
    draw(c, t, { alpha = 1 } = {}) {
      const turn = during(t, lit, 0.25, ease.camera), now = tick(c, t); c.save(); c.globalAlpha *= goes(t, leave) * alpha;
      data.forEach((d, i) => {
        const k = ease.slide((t - born(i)) / grow), r = rs[i] * Math.sqrt(k), me = d[0] === hot, on = comes(t, born(i)), v = words(show(now >= born(i) + grow ? d[1] : d[1] * ease.slide((now - born(i)) / grow)), size * 1.15, L, 700, true), name = words(String(d[0]), size * 0.85, L, 500);
        dot(c, mid[i], floor - r, r).fillStyle = me ? mixColor(L.quiet, L.accent, turn) : L.quiet; c.fill(); say(c, v, mid[i] - v.w / 2, floor - 2 * r - size * 0.5, on, L.ink); say(c, name, mid[i] - name.w / 2, floor + size * 1.25, on, L.soft);
      });
      c.restore();
    } };
}

// ---------- maps ----------
/** place: what `scout.py map Nigeria` or `scout.py map world` wrote (load it with fetch in load()). hot: a name, a code, or a list.
 *  values: { name or code: number } colours places from grey to the accent. from: where the wave of places begins. */
export function map({ place, box: [x, y, w, h], hot = [], values, start = 0, spread = 0.7, point, from, look: L = look(), leave = Infinity }) {
  const k = Math.min(w / place.width, h / place.height), ox = x + (w - place.width * k) / 2, oy = y + (h - place.height * k) / 2, wanted = [].concat(hot), is = (p, q) => p.name === q || p.code === q, find = (q) => place.places.find((p) => is(p, q)) ?? stop(q), stop = (q) => { throw new Error(`"${q}" is not on this map. Places: ${place.places.slice(0, 60).map((p) => p.name).join(", ")}`); };
  wanted.forEach(find); const origin = from ? find(from) : wanted.length ? find(wanted[0]) : { x: place.width / 2, y: place.height / 2 }, far = Math.max(...place.places.map((p) => Math.hypot(p.x - origin.x, p.y - origin.y))) || 1;
  const list = place.places.map((p) => ({ ...p, shape: new Path2D(p.path), late: Math.hypot(p.x - origin.x, p.y - origin.y) / far, hot: wanted.some((q) => is(p, q)), value: values?.[p.code] ?? values?.[p.name] })), nums = list.map((p) => p.value).filter((v) => v != null), lo = Math.min(...nums), hi = Math.max(...nums), last = start + spread + 0.35, lit = point ?? last + 0.1;
  return { done: wanted.length ? lit + 0.3 : last, lands: wanted.length ? [{ at: lit, what: wanted.join(", ") }] : [], cues: wanted.length ? [{ at: lit, file: "land-soft-*", gain: -4 }] : [], scale: k, spot: (q) => { const p = find(q); return { x: ox + p.x * k, y: oy + p.y * k }; },
    /** only: a function to draw just some places. lift: moves the hot ones up by so many pixels, over a shadow. */
    draw(c, t, { alpha = 1, only, lift = 0 } = {}) {
      const turn = during(t, lit, 0.35, ease.camera); c.save(); c.globalAlpha *= goes(t, leave) * alpha; c.translate(ox, oy); c.scale(k, k); c.lineJoin = "round"; c.lineWidth = 1.6 / k; c.strokeStyle = L.ground; const base = c.globalAlpha;
      for (const over of [false, true]) for (const p of list) {
        if (p.hot !== over || (only && !only(p))) continue; const a = comes(t, start + p.late * spread, 0.5); if (a <= 0.002) continue;
        c.globalAlpha = base * a; c.save(); if (over && lift) { c.save(); c.globalAlpha *= 0.4; c.translate(0, (lift * 0.35) / k); c.fillStyle = "#000000"; c.fill(p.shape); c.restore(); c.translate(0, -lift / k); }
        c.fillStyle = p.value != null ? mixColor(L.faint, L.accent, 0.12 + 0.88 * remap(p.value, lo, hi)) : over ? mixColor(L.quiet, L.accent, turn) : mixColor(L.quiet, L.faint, wanted.length ? 0.55 * turn : 0); c.fill(p.shape); c.stroke(p.shape); c.restore();
      }
      c.restore();
    } };
}
