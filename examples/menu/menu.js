// Both menus behave the same: press, choose, Escape, a press outside, arrow keys. Only the movement differs, and that is all in menu.css.
for (const box of document.querySelectorAll(".box")) {
  const main = box.querySelector(".main"), items = [...box.querySelectorAll(".item")], toast = box.parentElement.querySelector(".toast"); let later;
  const open = (yes) => { box.toggleAttribute("data-open", yes); main.setAttribute("aria-expanded", yes); };
  const say = (text) => { document.querySelector(".status").textContent = text; };
  main.addEventListener("click", (e) => { clearTimeout(later); box.removeAttribute("data-done"); const yes = !box.hasAttribute("data-open"); open(yes); if (yes && e.detail === 0) items[0].focus(); });          // detail 0: the keyboard pressed it
  for (const item of items) item.addEventListener("click", () => {
    open(false); main.focus({ preventScroll: true }); if (item !== items[0]) return;
    say("Link copied"); (toast ?? box).toggleAttribute(toast ? "data-open" : "data-done", true); clearTimeout(later); later = setTimeout(() => (toast ?? box).removeAttribute(toast ? "data-open" : "data-done"), 1600);
  });
  box.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && box.hasAttribute("data-open")) { open(false); main.focus(); }
    const step = { ArrowDown: 1, ArrowUp: -1 }[e.key], at = items.indexOf(document.activeElement); if (step && box.hasAttribute("data-open")) { e.preventDefault(); items[(at + step + items.length) % items.length].focus(); }
  });
  document.addEventListener("pointerdown", (e) => { if (!box.contains(e.target)) open(false); });
}
