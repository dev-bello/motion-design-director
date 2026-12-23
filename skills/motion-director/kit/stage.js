// stage.js: a small film stage for a browser page. No dependencies.
//
//   import { film, type } from "/kit/stage.js";
//   film({ width: 1920, height: 1080, fps: 60, seconds: 6, ground: "#F4F2EE", draw(s, t) { ... } });
//
// draw(s, t) is called for a moment in time and paints it from nothing. It must not remember earlier calls.
// load(s) runs once before the first frame: fetch pictures and data there.
// cues: the film's sounds, as mix.py wants them, or a function that returns them: [{ at: 1.2, file: "land-soft-*" }, ...] or
//       { effects: [...], music: {...}, voice: [...] }. render.mjs mixes them into the film, the preview plays them.
// Things painted later sit on top. What `s` can do:
//
//   s.paint((c) => {...})        draw with a normal canvas context, in film pixels
//   s.card(name, w, h, draw, key)  make a flat picture once (redrawn only when `key` changes)
//   s.put(name, {x, y, z, rx, ry, rz, scale, alpha, blur, shadow})   place that picture in 3D space
//   s.relief(name, photo, {w})   a cut-out photo that a lamp can move over: s.put(name, { lamp: { from: 200, height: 25 } })
//   s.camera({x, y, z, rx, ry, rz, lens, focus, aperture})   move the camera, choose what is sharp
//   s.blobs(shapes, {color, melt})   circles and rounded boxes that melt into each other
//   s.glass({x, y, w, h, r, ...})    a piece of glass that bends what is already painted
//   s.dots(list)                 up to 200,000 round dots in 3D space, each with its own focus blur
//
// Space: z = 0 is the picture plane, 1 unit = 1 film pixel, positive z comes towards you, y goes down.
// Every frame is the average of many moments while the shutter is open, added up as light. That is motion
// blur the way a camera does it: fast things smear, still things stay sharp, nothing to tune.

const VERT = `#version 300 es
in vec2 a; uniform mat4 m; uniform vec4 box; out vec2 uv; void main(){ uv = mix(box.xy, box.zw, a); gl_Position = m * vec4(uv - 0.5, 0.0, 1.0); }`;
const FULL = `#version 300 es
in vec2 a; out vec2 uv; void main(){ uv = a; gl_Position = vec4(a * 2.0 - 1.0, 0.0, 1.0); }`;
const HEAD = `#version 300 es
precision highp float; in vec2 uv; out vec4 o; `;
// a flat copy of a full-frame picture
const COPY = HEAD + `uniform sampler2D s; uniform float k; void main(){ o = texture(s, vec2(uv.x, 1.0 - uv.y)) * k; }`;
// a card in space, with a round lens blur that grows with distance from the sharp plane
const CARD = HEAD + `uniform sampler2D s, bump; uniform vec2 texels, lens; uniform float k, blur, spin; uniform vec4 tint, lamp;
vec4 lit(vec2 p, float lod){ vec4 c = textureLod(s, p, lod); if (lamp.w < 0.0) return c; vec3 n = textureLod(bump, p, lod).xyz * 2.0 - 1.0; return vec4(min(c.rgb * (lamp.w + max(dot(n, lamp.xyz), 0.0)), c.a), c.a); }
void main(){
  float d = 1.0 / gl_FragCoord.w, r = blur + lens.y * abs(1.0 - lens.x / d);
  vec2 dx = dFdx(uv), dy = dFdy(uv); vec4 c = vec4(0.0);
  if (r < 0.6) { if (all(greaterThanEqual(uv, vec2(0.0))) && all(lessThanEqual(uv, vec2(1.0)))) c = lamp.w < 0.0 ? texture(s, uv) : lit(uv, max(0.0, log2(max(length(dx * texels), length(dy * texels))))); }
  else { const int N = 40; float px = max(length(dx * texels), length(dy * texels)), lod = max(0.0, log2(px * r * 1.7 / sqrt(float(N))));
    for (int i = 0; i < N; i++) { float q = sqrt((float(i) + 0.5) / float(N)) * r, w = float(i) * 2.39996323 + spin; vec2 p = uv + dx * cos(w) * q + dy * sin(w) * q;
      if (all(greaterThanEqual(p, vec2(0.0))) && all(lessThanEqual(p, vec2(1.0)))) c += lit(p, lod); }
    c /= float(N); }
  c = mix(c, vec4(tint.rgb * c.a, c.a), tint.a); o = c * k; }`;
// shapes that melt together
const BLOB = HEAD + `uniform vec2 size; uniform vec4 A[48]; uniform float B[48]; uniform int n; uniform float melt, soft; uniform vec4 color;
float box(vec2 p, vec2 h, float r){ vec2 q = abs(p) - h + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
void main(){ vec2 p = vec2(uv.x, 1.0 - uv.y) * size; float d = 1e6;
  for (int i = 0; i < n; i++) { float e = box(p - A[i].xy, A[i].zw, B[i]); if (melt > 0.0) { float h = clamp(0.5 + 0.5 * (d - e) / melt, 0.0, 1.0); d = mix(d, e, h) - melt * h * (1.0 - h); } else d = min(d, e); }
  float a = soft > 0.0 ? 1.0 - smoothstep(-soft, soft, d) : clamp(0.5 - d, 0.0, 1.0); o = vec4(color.rgb, 1.0) * color.a * a; }`;
// glass: bends the picture near its edge, softens it inside, catches light on the rim
const GLASS = HEAD + `uniform sampler2D s; uniform vec2 size, at, half_; uniform float r, rim, bend, frost, alpha, light, split; uniform vec4 tint;
float box(vec2 p){ vec2 q = abs(p) - half_ + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
vec4 look(vec2 p, float lod){ return textureLod(s, vec2(p.x, size.y - p.y) / size, lod); }
void main(){ vec2 p = vec2(uv.x, 1.0 - uv.y) * size - at; float d = box(p), a = clamp(0.5 - d, 0.0, 1.0); if (a <= 0.0) { o = vec4(0.0); return; }
  vec2 e = vec2(0.75, 0.0), g = vec2(box(p + e.xy) - box(p - e.xy), box(p + e.yx) - box(p - e.yx)); g /= max(length(g), 1e-4);
  float k = clamp(1.0 + d / rim, 0.0, 1.0), lift = k * k * k, lod = log2(1.0 + frost); vec2 q = p + at, off = -g * bend * lift;
  vec4 c; c.r = look(q + off * (1.0 - split), lod).r; c.g = look(q + off, lod).g; c.b = look(q + off * (1.0 + split), lod).b; c.a = 1.0;
  c.rgb = mix(c.rgb, tint.rgb, tint.a);
  float edge = smoothstep(-2.2, -0.4, d), face = dot(g, normalize(vec2(-0.5, -0.86))); c.rgb += light * edge * (0.75 * pow(max(face, 0.0), 1.5) + 0.35 * pow(max(-face, 0.0), 2.0)) + light * 0.10 * lift * max(face, 0.0);
  o = vec4(min(c.rgb, 1.0), 1.0) * a * alpha; }`;
// thousands of dots in space, each with its own lens blur
const DOTV = `#version 300 es
in vec2 a; in vec4 p, c; uniform mat4 view; uniform vec3 lens; uniform vec2 size; out vec2 q; out vec4 col; out vec2 shape;
void main(){ vec4 v = view * vec4(p.xyz, 1.0); float d = -v.z, s = lens.x / d, R = p.w * s, b = lens.z * abs(1.0 - lens.y / d), big = max(R, b), edge = min(R, b) + 0.5; q = (a * 2.0 - 1.0) * (big + edge + 1.0); shape = vec2(big, edge);
  col = vec4(c.rgb, 1.0) * c.a * (b > R ? R * R / (b * b) : 1.0); vec2 at = vec2(v.x, v.y) * s + size * 0.5 + q; gl_Position = d > 20.0 ? vec4(at.x / size.x * 2.0 - 1.0, 1.0 - at.y / size.y * 2.0, 0.0, 1.0) : vec4(2.0, 2.0, 2.0, 1.0); }`;
const DOTF = `#version 300 es
precision highp float; in vec2 q; in vec4 col; in vec2 shape; out vec4 o; void main(){ o = col * (1.0 - smoothstep(shape.x - shape.y, shape.x + shape.y, length(q))); }`;
// one moment of light added to the frame
const ADD = HEAD + `uniform sampler2D s; uniform float k; vec3 lin(vec3 c){ return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
void main(){ vec4 c = texture(s, uv); vec3 v = c.a > 0.0 ? c.rgb / c.a : vec3(0.0); o = vec4(lin(clamp(v, 0.0, 1.0)) * c.a, c.a) * k; }`;
// light back to screen colours, with a trace of noise so gradients never show steps
const SHOW = HEAD + `uniform sampler2D s; uniform float flip, grain, seed, clear; vec3 gam(vec3 c){ return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }
float h(vec2 p, float z){ vec3 q = fract(vec3(p.xyx) * 0.1031 + z * 0.137); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void main(){ vec4 c = texture(s, vec2(uv.x, mix(uv.y, 1.0 - uv.y, flip))); vec3 v = gam(clamp(c.a > 0.0 ? c.rgb / c.a : vec3(0.0), 0.0, 1.0)); vec2 p = gl_FragCoord.xy;
  float n = h(p, seed) + h(p + 91.7, seed + 3.1) - 1.0; v += n * (1.0 / 255.0) + (grain > 0.0 ? (h(p + 17.0, seed + 7.7) + h(p + 53.0, seed + 11.3) - 1.0) * grain * (0.35 + 0.65 * (1.0 - abs(2.0 * dot(v, vec3(0.2126, 0.7152, 0.0722)) - 1.0))) : 0.0);
  o = clear > 0.5 ? vec4(v, c.a) : vec4(v, 1.0); }`;

const rgb = (c) => { const s = c.replace("#", ""), f = s.length < 6 ? [...s].map((x) => x + x).join("") : s; return [0, 2, 4].map((i) => parseInt(f.slice(i, i + 2), 16) / 255); };
const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
const M = {
  move: (x, y, z) => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]),
  size: (x, y) => new Float32Array([x, 0, 0, 0, 0, y, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]),
  rx: (a) => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]); },
  ry: (a) => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]); },
  rz: (a) => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); },
};
const RAD = Math.PI / 180;

// ---------- type ----------
// Letters drawn straight onto a canvas snap to whole pixels, so slow moves make them tremble. Here each letter is
// drawn once, large, and then moved as a picture. It lands exactly where you ask, between pixels too.
const sprites = new Map(), ruler = document.createElement("canvas").getContext("2d");
function sprite(font, px, text, color, blur) {
  const step = 2 ** (Math.ceil(Math.log2(Math.max(8, px)) * 2) / 2), key = `${font}|${step.toFixed(2)}|${text}|${color}|${blur}`;
  let s = sprites.get(key);
  if (s) return s;
  const c = document.createElement("canvas"), g = c.getContext("2d"), f = font.replace("$", step + "px"); ruler.font = f; ruler.letterSpacing = "0px";
  const w = ruler.measureText(text), pad = Math.ceil(step * 0.12 + blur * 3 + 4), L = Math.ceil(w.actualBoundingBoxLeft) + pad, up = Math.ceil(w.actualBoundingBoxAscent) + pad;
  c.width = Math.max(1, L + Math.ceil(w.actualBoundingBoxRight) + pad); c.height = Math.max(1, up + Math.ceil(w.actualBoundingBoxDescent) + pad);
  g.font = f; g.fillStyle = color; if (blur) g.filter = `blur(${blur}px)`; g.fillText(text, L, up);
  s = { c, L, up, step }; sprites.set(key, s); if (sprites.size > 900) sprites.delete(sprites.keys().next().value);
  return s;
}
/** Lays out one line of text. x is the left end, y the baseline.
 *    const title = type("Everything moves", { size: 220, weight: 700, family: "Inter", tracking: -0.04 });
 *    title.draw(c, x, y, { color: "#111", each: (g) => ({ dy: 40, alpha: 0.5, scale: 1, rot: 0, blur: 0, color }) });
 *  g is { i, ch, x, w, word, inWord }. title.w is its width; title.cap the height of a capital letter. */
export function type(text, { size = 100, weight = 700, family = "system-ui", tracking = -0.03, tabular = false } = {}) {
  const font = `${weight} $ ${family}`, big = 512, k = size / big, glyphs = []; ruler.font = font.replace("$", big + "px"); ruler.letterSpacing = "0px"; ruler.fontVariantCaps = "normal";
  const digit = tabular ? Math.max(...[..."0123456789"].map((d) => ruler.measureText(d).width)) : 0; let x = 0, word = 0, inWord = 0, prev = "";
  for (const [i, ch] of [...text].entries()) {
    const w = ruler.measureText(ch).width, kern = prev && !(tabular && /\d/.test(ch + prev)) ? ruler.measureText(prev + ch).width - ruler.measureText(prev).width - w : 0, own = tabular && /\d/.test(ch) ? digit : w;
    x += kern * k; if (ch === " ") { word++; inWord = 0; } else glyphs.push({ i, ch, x: x + ((own - w) / 2) * k, w: w * k, word, inWord: inWord++ });
    x += own * k + tracking * size; prev = ch;
  }
  const cap = ruler.measureText("H").actualBoundingBoxAscent * k, low = ruler.measureText("x").actualBoundingBoxAscent * k;
  return { text, size, w: x - tracking * size, cap, low, glyphs, draw(c, x0, y0, { color = "#000", alpha = 1, each } = {}) {
    const m = c.getTransform(), real = Math.hypot(m.a, m.b);
    for (const g of glyphs) {
      const e = each?.(g) ?? {}, a = alpha * (e.alpha ?? 1), sc = e.scale ?? 1; if (a <= 0.002 || sc <= 0.001) continue;
      const px = size * real * Math.max(1, sc), blur = e.blur ? Math.round(e.blur * real * 2) / 2 : 0, s = sprite(font, px, g.ch, e.color ?? color, blur && Math.round(blur * (2 ** (Math.ceil(Math.log2(Math.max(8, px)) * 2) / 2)) / (size * real) * 2) / 2), f = size / s.step;
      c.save(); c.globalAlpha *= Math.min(1, a); c.imageSmoothingQuality = "high"; c.translate(x0 + g.x + g.w / 2 + (e.dx ?? 0), y0 - low / 2 + (e.dy ?? 0)); if (e.rot) c.rotate(e.rot * RAD); c.scale(sc * (e.sx ?? 1), sc * (e.sy ?? 1));
      c.drawImage(s.c, -g.w / 2 - s.L * f, low / 2 - s.up * f, s.c.width * f, s.c.height * f); c.restore();
    }
  } };
}
/** A rounded box path. r can be larger than half the height: it stops at a pill. */
/** One object, cut out: its brightness is read as height, its outline as a soft hill. Gives the picture, with its own light evened out, and the way every point faces. */
function sculpt(photo, { dome = 1, rough = 1, even = 0.35 }) {
  const w = photo.width, h = photo.height, n = w * h, c = new OffscreenCanvas(w, h).getContext("2d", { willReadFrequently: true }); c.drawImage(photo, 0, 0);
  const img = c.getImageData(0, 0, w, h), px = img.data, light = new Float32Array(n), up = new Float32Array(n); let sum = 0, all = 1e-6;
  for (let i = 0; i < n; i++) { const a = px[4 * i + 3] / 255; light[i] = (0.2126 * px[4 * i] + 0.7152 * px[4 * i + 1] + 0.0722 * px[4 * i + 2]) / 255; sum += light[i] * a; all += a; }
  // the large shape is worked out on a coarse grid with room around it, so that the edge of the picture leaves no trace
  const mean = sum / all, g = Math.max(1, Math.round(w / 240)), pad = Math.ceil((w * 0.5) / g), W = Math.ceil(w / g) + 2 * pad, H = Math.ceil(h / g) + 2 * pad, solid = new Float32Array(W * H), broad = new Float32Array(W * H).fill(mean);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, a = px[4 * i + 3] / 255 / g / g, j = (Math.floor(y / g) + pad) * W + Math.floor(x / g) + pad; solid[j] += a; broad[j] += (light[i] - mean) * a; light[i] = mean + (light[i] - mean) * Math.min(1, a * g * g); }
  const slide = (from, r, lines, long, step, next) => { const to = new Float32Array(from.length); for (let l = 0; l < lines; l++) { const o = l * next, at = (i) => from[o + Math.min(long - 1, Math.max(0, i)) * step]; let v = 0; for (let i = -r; i <= r; i++) v += at(i); for (let i = 0; i < long; i++) { to[o + i * step] = v / (2 * r + 1); v += at(i + r + 1) - at(i - r); } } return to; };
  const smooth = (f, r) => { r = Math.max(1, Math.round(r / g)); for (let k = 0; k < 3; k++) f = slide(slide(f, r, H, W, 1, W), r, W, H, W, 1); return f; };
  const hill = smooth(solid, w / 9), wide = smooth(broad, w / 18), way = new ImageData(w, h), q = way.data, deep = rough * (w / 60), high = (dome * w * 0.17) / (2 * g);
  const read = (f, x, y) => { const X = (x + 0.5) / g - 0.5 + pad, Y = (y + 0.5) / g - 0.5 + pad, i = Math.floor(X), j = Math.floor(Y), a = X - i, b = Y - j, o = j * W + i; return (f(o) * (1 - a) + f(o + 1) * a) * (1 - b) + (f(o + W) * (1 - a) + f(o + W + 1) * a) * b; };
  for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i++) { const l = read((o) => wide[o], x, y), k = Math.pow(mean / Math.max(0.04, l), even), e = x > 0 && x < w - 1 ? (light[i - 1] + 2 * light[i] + light[i + 1]) / 4 : light[i]; up[i] = deep * (e - l); for (let j = 0; j < 3; j++) px[4 * i + j] *= k; }
  for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i++) {
    const a = (up[i - (x > 0)] - up[i + (x < w - 1)]) / 2 + high * read((o) => hill[o - 1] - hill[o + 1], x, y), b = (up[y ? i - w : i] - up[y < h - 1 ? i + w : i]) / 2 + high * read((o) => hill[o - W] - hill[o + W], x, y), d = 127.5 / Math.hypot(a, b, 1);
    q[4 * i] = 127.5 + a * d; q[4 * i + 1] = 127.5 + b * d; q[4 * i + 2] = 127.5 + d; q[4 * i + 3] = 255;
  }
  c.putImageData(img, 0, 0); return { picture: c.canvas, way };
}
export function box(c, x, y, w, h, r) { c.beginPath(); c.roundRect(Math.min(x, x + w), Math.min(y, y + h), Math.abs(w), Math.abs(h), Math.max(0, Math.min(r, Math.abs(w) / 2, Math.abs(h) / 2))); return c; }
export function dot(c, x, y, r) { c.beginPath(); c.arc(x, y, Math.max(0, r), 0, 7); return c; }

// ---------- the stage ----------
export function film({ width: W = 1920, height: H = 1080, fps = 60, seconds = 5, ground = "#ffffff", shutter = 0.5, samples = 16, grain = 0, sound = window.filmSound, cues, load, draw }) {
  const q = new URLSearchParams(location.search), rendering = q.has("render"), SS = rendering ? 2 : Math.min(2, devicePixelRatio || 1);
  const canvas = document.createElement("canvas"); canvas.width = W; canvas.height = H; document.body.append(canvas);
  document.head.append(Object.assign(document.createElement("style"), { textContent: "html,body{margin:0;height:100%;background:#1a1b1e;overflow:hidden}body{display:grid;place-items:center}canvas{max-width:100vw;max-height:calc(100vh - 44px);display:block}" }));
  const gl = canvas.getContext("webgl2", { antialias: false, alpha: false, preserveDrawingBuffer: true });
  if (!gl || !gl.getExtension("EXT_color_buffer_float")) { document.body.textContent = "This browser has no WebGL 2 with float buffers. Use a current Chrome."; throw new Error("no WebGL 2"); }
  const aniso = gl.getExtension("EXT_texture_filter_anisotropic"), exact = gl.getExtension("EXT_float_blend");
  const program = (v, f) => { const p = gl.createProgram(); for (const [k, src] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const s = gl.createShader(k); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s); } gl.bindAttribLocation(p, 0, "a"); gl.bindAttribLocation(p, 1, "p"); gl.bindAttribLocation(p, 2, "c"); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const at = {}; return { p, u: (n) => (at[n] ??= gl.getUniformLocation(p, n)) }; };
  const P = { copy: program(FULL, COPY), card: program(VERT, CARD), blob: program(FULL, BLOB), glass: program(FULL, GLASS), add: program(FULL, ADD), show: program(FULL, SHOW), dots: program(DOTV, DOTF) };
  const corners = gl.createBuffer(), many = gl.createBuffer(), manyVao = gl.createVertexArray(); gl.bindBuffer(gl.ARRAY_BUFFER, corners); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  gl.bindVertexArray(manyVao); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, many); for (const i of [1, 2]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 4, gl.FLOAT, false, 32, (i - 1) * 16); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null);
  const texture = (mip) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR); if (mip && aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8); return t; };
  const target = (fmt, mip) => { const t = texture(mip); gl.texStorage2D(gl.TEXTURE_2D, mip ? Math.floor(Math.log2(Math.max(W, H))) + 1 : 1, fmt, W, H); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f }; };
  const moment = target(gl.RGBA16F, true), light = target(exact ? gl.RGBA32F : gl.RGBA16F, false), done = target(gl.RGBA8, false); let behind;
  gl.bindTexture(gl.TEXTURE_2D, light.t); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); // 32-bit light cannot be smoothed, and need not be
  const use = (p, tex, fb) => { gl.useProgram(p.p); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, W, H); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); }, quad = () => gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.disable(gl.DEPTH_TEST);
  const pad = document.createElement("canvas"); pad.width = W * SS; pad.height = H * SS; const ctx = pad.getContext("2d"), paper = texture(false), cards = new Map(); let view, cam, spin = 0, frame = 0;

  const s = {
    W, H, fps, seconds,
    paint(fn) { // c.now is the time of the whole frame. Use it for digits: they change between frames, never within one
      ctx.reset(); ctx.scale(SS, SS); ctx.now = frame; fn(ctx);
      gl.bindTexture(gl.TEXTURE_2D, paper); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, pad);
      use(P.copy, paper, moment.f); gl.uniform1f(P.copy.u("k"), 1); quad();
    },
    camera({ x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, lens = 35, focus = 0, aperture = 0 } = {}) {
      const D = H / 2 / Math.tan((lens * RAD) / 2); cam = { D, focus: D + z - focus, aperture };
      view = mul(mul(M.rz(-rz * RAD), mul(M.rx(-rx * RAD), M.ry(-ry * RAD))), M.move(-W / 2 - x, -H / 2 - y, -D - z));
    },
    /** Where a point in space lands on the picture, how large things are there, and how blurred. For drawing dots, lines and labels by hand. */
    project(x, y, z = 0) { const v = [0, 1, 2].map((r) => view[r] * x + view[4 + r] * y + view[8 + r] * z + view[12 + r]), d = -v[2]; return { x: W / 2 + (v[0] * cam.D) / d, y: H / 2 + (v[1] * cam.D) / d, scale: d > 1 ? cam.D / d : 0, depth: d, blur: cam.aperture * Math.abs(1 - cam.focus / d) }; },
    card(name, w, h, fn, key = "", detail = 2) {
      let k = cards.get(name); if (k && k.key === key) return name;
      if (!k) { k = { c: document.createElement("canvas"), t: texture(true) }; cards.set(name, k); }
      Object.assign(k, { key, w, h }); k.c.width = Math.round(w * detail); k.c.height = Math.round(h * detail); const c = k.c.getContext("2d"); c.scale(detail, detail); fn(c, w, h);
      gl.bindTexture(gl.TEXTURE_2D, k.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, k.c); gl.generateMipmap(gl.TEXTURE_2D); return name;
    },
    /** photo: one object with a clear ground (cutout.py makes it). w: its width in film pixels. dome: how round it is. rough: how deep its surface is. Call it in load. */
    relief(name, photo, { w = photo.width, ...how } = {}) {
      const made = sculpt(photo, how), k = { key: "", w, h: (w * photo.height) / photo.width, c: made.picture, t: texture(true), n: texture(true) }; cards.set(name, k);
      gl.bindTexture(gl.TEXTURE_2D, k.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, k.c); gl.generateMipmap(gl.TEXTURE_2D);
      gl.bindTexture(gl.TEXTURE_2D, k.n); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, made.way); gl.generateMipmap(gl.TEXTURE_2D); return name;
    },
    /** lamp, for a relief: from = the side the light comes from in degrees (0 right, 90 below, 180 left, 270 above), height = 5 (grazing) to 90 (overhead), dark = what is left in the shade, power = its strength. */
    put(name, { x = W / 2, y = H / 2, z = 0, rx = 0, ry = 0, rz = 0, scale = 1, sx = 1, sy = 1, alpha = 1, blur = 0, tint, tintBy = 1, shadow, lamp } = {}) {
      const k = cards.get(name); if (!k) throw new Error(`No card called "${name}". Make it first with s.card(...)`); if (alpha <= 0.001) return;
      if (shadow) s.put(name, { x: x + (shadow.x ?? 0), y: y + (shadow.y ?? 40), z: z + (shadow.z ?? -1), rx, ry, rz, scale: scale * (shadow.scale ?? 1), sx, sy, alpha: alpha * (shadow.alpha ?? 0.2), blur: shadow.blur ?? 40, tint: shadow.color ?? "#000000" });
      const at = M.move(x, y, z), turn = mul(M.rz(rz * RAD), mul(M.ry(ry * RAD), M.rx(rx * RAD))), w = k.w * scale * sx, h = k.h * scale * sy, model = mul(mul(at, turn), M.size(w, h));
      const lens = new Float32Array([(2 * cam.D) / W, 0, 0, 0, 0, (-2 * cam.D) / H, 0, 0, 0, 0, -1, -1, 0, 0, -20, 0]), far = Math.hypot(w, h) / 2, here = -(view[2] * x + view[6] * y + view[10] * z + view[14]); if (here + far < 10) return;
      const r = blur + cam.aperture * Math.max(Math.abs(1 - cam.focus / Math.max(10, here - far)), Math.abs(1 - cam.focus / (here + far))), px = (Math.min(r, 400) * Math.max(here + far, 1)) / cam.D, mx = Math.min(4, px / Math.abs(w || 1)), my = Math.min(4, px / Math.abs(h || 1));
      use(P.card, k.t, moment.f); const u = P.card.u; gl.uniformMatrix4fv(u("m"), false, mul(lens, mul(view, model))); gl.uniform4f(u("box"), -mx, -my, 1 + mx, 1 + my); gl.uniform2f(u("texels"), k.c.width, k.c.height); gl.uniform2f(u("lens"), cam.focus, cam.aperture);
      gl.uniform1f(u("k"), alpha); gl.uniform1f(u("blur"), blur); gl.uniform1f(u("spin"), spin); const t = tint ? rgb(tint) : [0, 0, 0]; gl.uniform4f(u("tint"), ...t, tint ? tintBy : 0);
      if (lamp && k.n) { const a = ((lamp.from ?? 225) - rz) * RAD, e = (lamp.height ?? 35) * RAD, p = lamp.power ?? 1; gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, k.n); gl.uniform1i(u("bump"), 1); gl.uniform4f(u("lamp"), Math.cos(a) * Math.cos(e) * p, Math.sin(a) * Math.cos(e) * p, Math.sin(e) * p, lamp.dark ?? 0.25); }
      else gl.uniform4f(u("lamp"), 0, 0, 1, -1);
      quad(); gl.activeTexture(gl.TEXTURE0);
    },
    /** shapes: {x, y, r} for a circle, {x, y, w, h, r} for a rounded box (x, y is the centre). melt: how far apart they start to join, in pixels. */
    blobs(shapes, { color = "#000000", melt = 0, alpha = 1, soft = 0 } = {}) {
      const list = shapes.slice(0, 48), A = new Float32Array(192), B = new Float32Array(48);
      list.forEach((b, i) => { const w = (b.w ?? b.r * 2) / 2, h = (b.h ?? b.r * 2) / 2; A.set([b.x, b.y, w, h], i * 4); B[i] = Math.min(b.r ?? 0, w, h); });
      use(P.blob, paper, moment.f); const u = P.blob.u; gl.uniform2f(u("size"), W, H); gl.uniform4fv(u("A"), A); gl.uniform1fv(u("B"), B); gl.uniform1i(u("n"), list.length); gl.uniform1f(u("melt"), melt); gl.uniform1f(u("soft"), soft); gl.uniform4f(u("color"), ...rgb(color), alpha); quad();
    },
    /** list: [{x, y, z, r, color, alpha}], or for speed a Float32Array with 8 numbers a dot: x, y, z, r, red, green, blue, alpha (0 to 1). */
    dots(list, n) {
      if (!(list instanceof Float32Array)) { const o = new Float32Array(list.length * 8); list.forEach((d, i) => o.set([d.x, d.y, d.z ?? 0, d.r, ...rgb(d.color ?? "#000000"), d.alpha ?? 1], i * 8)); list = o; }
      use(P.dots, paper, moment.f); const u = P.dots.u; gl.uniformMatrix4fv(u("view"), false, view); gl.uniform3f(u("lens"), cam.D, cam.focus, cam.aperture); gl.uniform2f(u("size"), W, H);
      gl.bindVertexArray(manyVao); gl.bindBuffer(gl.ARRAY_BUFFER, many); gl.bufferData(gl.ARRAY_BUFFER, list, gl.DYNAMIC_DRAW); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, n ?? list.length / 8); gl.bindVertexArray(null);
    },
    /** rim: width of the curved edge. bend: how far it pulls the picture. frost: blur inside. light: brightness of the rim. split: colour fringe. */
    glass({ x, y, w, h, r = 40, rim = 34, bend = 46, frost = 2, light: lit = 0.6, split = 0.06, alpha = 1, tint = "#ffffff", tintBy = 0.08 }) {
      behind ??= target(gl.RGBA16F, true); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, moment.f); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, behind.f); gl.blitFramebuffer(0, 0, W, H, 0, 0, W, H, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.bindTexture(gl.TEXTURE_2D, behind.t); gl.generateMipmap(gl.TEXTURE_2D);
      use(P.glass, behind.t, moment.f); const u = P.glass.u; gl.uniform2f(u("size"), W, H); gl.uniform2f(u("at"), x, y); gl.uniform2f(u("half_"), w / 2, h / 2); gl.uniform1f(u("r"), Math.min(r, w / 2, h / 2)); gl.uniform1f(u("rim"), rim); gl.uniform1f(u("bend"), bend); gl.uniform1f(u("frost"), frost); gl.uniform1f(u("light"), lit); gl.uniform1f(u("split"), split); gl.uniform1f(u("alpha"), alpha); gl.uniform4f(u("tint"), ...rgb(tint), tintBy); quad();
    },
  };

  function one(t) { // one moment, painted from nothing
    gl.bindFramebuffer(gl.FRAMEBUFFER, moment.f); const g = typeof ground === "function" ? ground(t) : ground; g ? gl.clearColor(...rgb(g), 1) : gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); s.camera(); draw(s, t);
  }
  function peek() { gl.bindTexture(gl.TEXTURE_2D, moment.t); gl.generateMipmap(gl.TEXTURE_2D); const lv = 4, w = Math.max(1, W >> lv), h = Math.max(1, H >> lv), f = (peek.f ??= gl.createFramebuffer()); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, moment.t, lv); const o = new Float32Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.FLOAT, o); return o; }
  function shoot(t, n, rate = fps) { // one frame: every moment while the shutter is open
    s.now = frame = t;
    const open = shutter / rate; let count = Math.max(1, Math.round(n));
    if (count > 1) { one(t - open / 2); const a = peek(); one(t + open / 2); const b = peek(); let d = 0; for (let i = 0; i < a.length; i++) { const e = Math.abs(a[i] - b[i]); if (e > d) d = e; } if (d < 0.002) count = 1; }
    gl.bindFramebuffer(gl.FRAMEBUFFER, light.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    for (let i = 0; i < count; i++) { spin = i * 1.7; one(count === 1 ? t : t + open * ((i + 0.5) / count - 0.5)); gl.blendFunc(gl.ONE, gl.ONE); use(P.add, moment.t, light.f); gl.uniform1f(P.add.u("k"), 1 / count); quad(); }
    gl.disable(gl.BLEND); return count;
  }
  function show(t, fb, flip) { use(P.show, light.t, fb); const u = P.show.u; gl.uniform1f(u("flip"), flip); gl.uniform1f(u("grain"), grain); gl.uniform1f(u("seed"), Math.round(t * fps) % 997); gl.uniform1f(u("clear"), ground === null ? 1 : 0); quad(); }

  const api = { width: W, height: H, fps, seconds, samples, clear: ground === null,
    /** Paints the frame at t and returns its raw RGBA bytes, top row first. rate: frames a second of the film being made. */
    pixels(t, n = samples, rate = fps) { const count = shoot(t, n, rate); show(t, done.f, 1); const o = new Uint8Array(W * H * 4); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, o); return { bytes: o, moments: count }; },
    view(t, n = 1) { shoot(t, n); show(t, null, 0); } };
  // fonts first: text measured before its font has loaded gets the letter widths of another font
  api.ready = (async () => { await Promise.all([...document.fonts].map((f) => f.load().catch(() => console.error(`The font "${f.family}" could not be loaded`)))); await load?.(s); const list = typeof cues === "function" ? cues() : cues; api.cues = Array.isArray(list) ? { effects: list } : list ?? null; shoot(0, 1); const e = gl.getError(); if (e) console.error(`The graphics card refused a command (WebGL error ${e})`); return true; })(); window.film = api;
  if (!rendering) api.ready.then(() => player(api, canvas, sound)); return api;
}

// ---------- the preview: space plays, arrows step a frame, G shows safe areas, B turns motion blur on ----------
/** Plays the film's cues straight from their files. Good enough to judge the timing. The real mix comes from mix.py. */
function speakers(list) {
  const out = new AudioContext(), ready = new Map(), playing = new Set(), turn = {}, get = (url) => ready.get(url) ?? ready.set(url, fetch(url).then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(new Error(url)))).then((b) => out.decodeAudioData(b)).catch(() => console.warn(`No such sound: ${url}`))).get(url);
  const kit = fetch("/kit/sounds/sounds.json").then((r) => r.json()).then((j) => j.sounds, () => []), loudest = (b) => { let m = 0, at = 0; const d = b.getChannelData(0); for (let i = 0; i < d.length; i++) if (Math.abs(d[i]) > m) { m = Math.abs(d[i]); at = i; } return at / b.sampleRate; };
  const all = kit.then((k) => Promise.all([...(list.effects ?? []).map((e) => ({ ...e, kind: "fx" })), ...(list.voice ?? []), ...(list.music ? [{ ...list.music, kind: "music" }] : [])].map(async (e) => {
    let name = e.file, own; if (!/\.\w+$/.test(name)) { const some = k.filter((s) => new RegExp("^" + name.replaceAll("*", ".*") + "\\.flac$").test(s.file)); own = some[(turn[name] = (turn[name] ?? -1) + 1) % (some.length || 1)]; if (own) name = "/kit/sounds/" + own.file; }
    const sound = await get(name); if (!sound) return null; const speed = 2 ** ((e.pitch ?? 0) / 12), inside = e.kind !== "fx" || e.hit === "start" ? 0 : typeof e.hit === "number" ? e.hit : e.hit === "end" ? sound.duration : own?.hit ?? loudest(sound); return { sound, speed, at: (e.at ?? 0) - inside / speed, from: e.from ?? 0, gain: 10 ** ((e.gain ?? 0) / 20), pan: e.pan ?? 0 };
  })));
  const quiet = () => { for (const p of playing) p.stop(); playing.clear(); };
  return { quiet, async play(t) { quiet(); await out.resume(); const base = performance.now(); for (const e of await all) { if (!e) continue; const late = t + (performance.now() - base) / 1000 - e.at, skip = Math.max(0, late) * e.speed + e.from; if (skip >= e.sound.duration) continue; const p = new AudioBufferSourceNode(out, { buffer: e.sound, playbackRate: e.speed }); p.connect(new GainNode(out, { gain: e.gain })).connect(new StereoPannerNode(out, { pan: e.pan })).connect(out.destination); p.start(out.currentTime + Math.max(0, -late), skip); playing.add(p); } } };
}
function player(api, canvas, sound) {
  const bar = document.createElement("div"); bar.innerHTML = `<style>.pl{position:fixed;inset:auto 0 0;height:44px;display:flex;gap:14px;align-items:center;padding:0 16px;font:14px ui-monospace,monospace;color:#d8d8dc;background:#1a1b1e}.pl input{flex:1;accent-color:#ff5a1f}.gd{position:fixed;pointer-events:none;border:2px dashed #ff5a1f}</style><div class="pl"><button>play</button><input type="range" min="0" max="${api.seconds}" step="any" value="0" aria-label="Time"><span></span></div>`; document.body.append(bar);
  const [btn, range, out] = [bar.querySelector("button"), bar.querySelector("input"), bar.querySelector("span")], audio = sound ? new Audio(sound) : null, live = !sound && api.cues ? speakers(api.cues) : null, guide = document.createElement("div"); guide.className = "gd"; guide.hidden = true; document.body.append(guide);
  let t = 0, on = false, last = 0, blur = false; const place = () => { const r = canvas.getBoundingClientRect(), tall = api.height > api.width, mx = tall ? 90 / 1080 : 0.05, my = tall ? 260 / 1920 : 0.05; Object.assign(guide.style, { left: r.left + r.width * mx + "px", top: r.top + r.height * my + "px", width: r.width * (1 - 2 * mx) + "px", height: r.height * (1 - 2 * my) + "px" }); };
  const go = (x) => { t = Math.min(api.seconds, Math.max(0, x)); api.view(t, blur ? 12 : 1); range.value = t; out.textContent = `${t.toFixed(2)} s   frame ${Math.round(t * api.fps)}`; }, play = (x) => { on = x; btn.textContent = on ? "pause" : "play"; last = performance.now(); if (audio) { audio.currentTime = t; on ? audio.play() : audio.pause(); } on ? live?.play(t) : live?.quiet(); };
  btn.onclick = () => { if (t >= api.seconds) t = 0; play(!on); btn.blur(); }; range.oninput = () => { play(false); go(+range.value); };
  addEventListener("keydown", (e) => { if (e.code === "Space") { e.preventDefault(); btn.onclick(); } else if (e.code === "ArrowRight" || e.code === "ArrowLeft") { e.preventDefault(); play(false); go((Math.round(t * api.fps) + (e.code === "ArrowRight" ? 1 : -1) * (e.shiftKey ? 10 : 1)) / api.fps); } else if (e.key === "g") { guide.hidden = !guide.hidden; place(); } else if (e.key === "b") { blur = !blur; go(t); } }); addEventListener("resize", place);
  (function tick(now) { if (on) { const next = audio ? audio.currentTime : t + (now - last) / 1000; last = now; if (next >= api.seconds) { t = 0; if (audio) { audio.currentTime = 0; audio.play(); } live?.play(0); go(0); } else go(next); } requestAnimationFrame(tick); })(performance.now()); go(+(new URLSearchParams(location.search).get("t") ?? 0));
}
