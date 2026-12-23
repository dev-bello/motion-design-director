// The page of Motion Director. Three things: films play when you see them, sound when you press, and one dot that never cuts.
const all = (q, from = document) => [...from.querySelectorAll(q)], calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, k) => a + (b - a) * k, smooth = (k) => k * k * k * (k * (k * 6 - 15) + 10);
const REPO = "https://github.com/dev-bello/motion-design-director/blob/main/skills/motion-director/";

// ---------- the twelve moves and the chapters ----------
const MOVES = [
  ["match", "Match cut", "One circle, one whole day."], ["through", "Through the letter", "The next scene was already inside."], ["freeze", "Freeze", "Time stops. The camera does not."],
  ["pullback", "Pull back", "A window, a city, a full stop."], ["become", "Become", "A button turns into its result."], ["people", "People", "Every dot is somebody."],
  ["glass", "Glass", "It bends what is behind it."], ["speak", "Speak", "Words at the speed of speech."], ["focus", "Focus", "The lens does the pointing."],
  ["hundred", "A hundred of us", "A map becomes a number."], ["mark", "The mark", "A logo that explains itself."], ["scale", "The scale opens", "The chart cannot hold it."],
];
document.querySelector(".moves").innerHTML = MOVES.map(([file, name, line]) => `<li><button aria-pressed="false" aria-label="${name}: hear it"><video src="media/moves/${file}.mp4" poster="media/moves/${file}.jpg" muted loop playsinline preload="none" width="640" height="360"></video><b aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4 10v4h3l4 3.5v-11L7 10z"/><path class="wave" d="M14.5 9a4 4 0 0 1 0 6M17 6.5a7.6 7.6 0 0 1 0 11"/><path class="mute" d="M15 9.5l5 5M20 9.5l-5 5"/></svg></b></button><h3><a href="${REPO}kit/moves/${file}.html">${name}</a></h3><p>${line}</p></li>`).join("");
const CHAPTERS = "Timing timing,Curves timing,Weight timing,Wind-up timing,Follow-through timing,Arcs timing,Becoming transitions,Match cut transitions,Order timing,Rhythm story,Camera camera,Focus camera,Depth camera,Light frame,Type type,Data data,Sound sound,Colour frame,Reveal transitions,Loop formats,Crowds data,Glass frame,Interface interface,Stillness wow";
document.querySelector(".table nav").innerHTML = CHAPTERS.split(",").map((c) => { const i = c.lastIndexOf(" "); return `<a href="${REPO}knowledge/${c.slice(i + 1)}.md" title="${c.slice(0, i)}">${c.slice(0, i)}</a>`; }).join("");

// ---------- films: they play while you see them. One sound at a time, and only when you press ----------
const films = all("video"), play = (v) => v.play().catch(() => {});
const buttonOf = (v) => v.closest("button") ?? v.parentElement.querySelector(".play");
function quiet(except) { for (const v of films) if (v !== except && !v.muted) { v.muted = true; buttonOf(v)?.setAttribute("aria-pressed", "false"); } }
const seen = new IntersectionObserver((list) => { for (const { target: v, isIntersecting: yes, intersectionRatio: r } of list) { if (yes && r > 0.25) { if (!calm || !v.muted) play(v); } else { if (!v.muted) quiet(); v.pause(); } } }, { threshold: [0, 0.25, 0.6] });
for (const v of films) {
  seen.observe(v); const b = buttonOf(v); if (!b) { if (calm && !v.closest(".table")) v.controls = true; continue; }
  b.addEventListener("click", () => { const on = v.muted; quiet(v); v.muted = !on; b.setAttribute("aria-pressed", String(on)); if (on) { v.currentTime = 0; play(v); } else if (calm) v.pause(); });
}

// ---------- copy ----------
for (const b of all("[data-copy]")) b.addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(b.dataset.copy); b.textContent = "Copied"; } catch { getSelection().selectAllChildren(b.previousElementSibling); b.textContent = "Press copy"; }
  setTimeout(() => (b.textContent = "Copy"), 1800);
});

// ---------- the dot. It is a full stop, then a play button, then a full stop again. It leaves to the side, travels along the edge, and comes in again: never over what you read ----------
if (!calm) {
  const dot = document.querySelector("#dot"), spots = all(".spot"), buttons = all(".play"); let places = [], edge = 0, now = null, last = 0, born = 0, running = false;
  document.documentElement.classList.add("live");
  const measure = () => { edge = document.documentElement.clientWidth - Math.max(10, parseFloat(getComputedStyle(document.querySelector("main .hero")).paddingRight) / 2); places = spots.map((s) => { const r = s.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 + scrollY, r: r.width }; }); wake(); };
  function target() {
    const eye = scrollY + Math.min(innerHeight * 0.62, places[0].y + scrollY * 1.5), i = clamp(places.findLastIndex((p) => p.y <= eye), 0, places.length - 1), a = places[i], b = places[i + 1]; if (!b) return { ...a };
    const way = clamp(((eye - a.y) / (b.y - a.y) - 0.25) / 0.6), leave = smooth(clamp(way / 0.3)), come = smooth(clamp((way - 0.7) / 0.3)), k = smooth(clamp((way - 0.12) / 0.76)), size = Math.exp(mix(Math.log(a.r), Math.log(b.r), k));
    return { x: mix(mix(a.x, Math.max(a.x, edge), leave), b.x, come), y: mix(a.y, b.y, k), r: mix(size, Math.min(size, 26), leave * (1 - come)), at: way < 0.015 ? i : way > 0.985 ? i + 1 : -1 };
  }
  function frame(time) {
    const dt = clamp((time - last) / 1000, 0.004, 0.05), to = target(); last = time; born ||= time;
    if (!now) now = { ...to, y: scrollY - 160 };
    const age = (time - born) / 1000, was = { ...now }, k = 1 - Math.exp(-dt * 16);
    if (age < 1.1) { const fall = clamp(age / 0.42), up = age > 0.42 ? Math.abs(Math.sin((age - 0.42) * 9.2)) * Math.exp(-(age - 0.42) * 6.5) * 90 : 0; now = { x: to.x, y: mix(scrollY - 160, to.y, fall * fall) - up, r: to.r }; }      // it drops in, and bounces to rest
    else now = { x: mix(now.x, to.x, k), y: mix(now.y, to.y, k), r: mix(now.r, to.r, k) };
    const dx = now.x - was.x, dy = now.y - was.y, speed = Math.hypot(dx, dy) / dt, long = 1 + Math.min(0.55, speed / 5200), turn = Math.atan2(dy, dx), s = now.r / 100;
    dot.style.transform = `translate(${now.x.toFixed(2)}px, ${(now.y - scrollY).toFixed(2)}px) rotate(${turn.toFixed(3)}rad) scale(${(s * long).toFixed(4)}, ${(s / long).toFixed(4)})`;
    const home = Math.hypot(now.x - to.x, now.y - to.y) < 14 ? spots[to.at ?? places.length - 1] : null; for (const b of buttons) b.classList.toggle("here", b.contains(home));      // the ring of a play button waits for its dot
    running = age < 1.15 || speed > 2 || Math.abs(now.r - to.r) > 0.05; if (running) requestAnimationFrame(frame);
  }
  function wake() { if (!running) { running = true; last = performance.now(); requestAnimationFrame(frame); } }
  addEventListener("scroll", wake, { passive: true }); addEventListener("resize", measure); new ResizeObserver(measure).observe(document.body); document.fonts.ready.then(measure); measure();
}
