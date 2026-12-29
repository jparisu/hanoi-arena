// Hanoi Arena — shared helpers used by every screen
//
// DOM helpers, navigation, texts and the board renderer. Nothing here knows about
// a specific screen.
//
// Text always reaches the page through textContent, never as HTML: names and
// descriptions are written by whoever submits a bot, and links by anybody.
//
// Loaded as a plain script (not an ES module): the whole app shares one global
// namespace by design, and plain scripts keep working without a bundler.
"use strict";

/* ---------------- element helpers ---------------- */
const $ = (id) => document.getElementById(id);
const el = (tag, cls, txt) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (txt != null) e.textContent = txt;
  return e;
};

function statTile(label, value) {
  const tile = el("div", "tile-stat");
  tile.appendChild(el("div", "tile-value", value));
  tile.appendChild(el("div", "tile-label", label));
  return tile;
}

function toast(msg) {
  const t = $("toast");
  t.textContent = msg;
  t.classList.remove("hidden");
  clearTimeout(toast._t);
  toast._t = setTimeout(() => t.classList.add("hidden"), 3500);
}

/* ---------------- navigation & theme ---------------- */
function showScreen(name) {
  for (const s of document.querySelectorAll(".screen")) s.classList.add("hidden");
  $(`screen-${name}`).classList.remove("hidden");
  if (name === "scoreboard") loadScoreboard();
}

function setupNav() {
  for (const btn of document.querySelectorAll("[data-nav]")) {
    btn.addEventListener("click", () => showScreen(btn.dataset.nav));
  }
  $("theme-toggle").addEventListener("click", () => {
    const root = document.documentElement;
    const next = root.dataset.theme === "light" ? "dark" : "light";
    root.dataset.theme = next;
    try { localStorage.setItem("hanoi-theme", next); } catch {}
  });
  try {
    const saved = localStorage.getItem("hanoi-theme");
    if (saved) document.documentElement.dataset.theme = saved;
  } catch {}
}

/* ---------------- texts ---------------- */
/* Every way a game can end; the keys are the results of hanoiarena.evaluation. */
const RESULT_TEXT = {
  solved: "Solved",
  move_timeout: "Too slow on a move",
  total_timeout: "Too slow in total",
  illegal_move: "Illegal move",
  error: "Crashed",
  build_timeout: "Too slow to start",
  build_error: "Crashed at the start",
};
const START_TEXT = { classic: "Tower", random: "Random", position: "Choose the position" };

/* Milliseconds in a readable unit; an em dash if there is no measure. */
function fmtTime(ms) {
  if (ms == null) return "—";
  if (ms >= 1000) return `${(ms / 1000).toFixed(1)} s`;
  return `${ms.toFixed(ms < 10 ? 3 : 1)} ms`;
}

/* ---------------- the board ---------------- */
/* Draw a state. Every peg is a button, so it works by mouse, touch and keyboard.
   Pegs are updated in place: rebuilding them would lose the keyboard focus.

   `onPick` receives the index of a peg; without it the board is read-only.
   `marks` maps a CSS class to the pegs that carry it, for example {selected: [0]}. */
function paintBoard(container, state, { discs, onPick = null, marks = {} }) {
  if (container.children.length !== state.pegs.length) {
    container.textContent = "";
    for (const _ of state.pegs) {
      const peg = el("button");
      peg.type = "button";
      peg.appendChild(el("span", "discs"));
      peg.appendChild(el("span", "peg-name"));
      container.appendChild(peg);
    }
  }
  container.style.setProperty("--count", discs);
  container.style.setProperty("--pegs", state.pegs.length);

  state.pegs.forEach((peg, index) => {
    const isTarget = index === state.target;
    const button = container.children[index];
    const [stack, name] = button.children;
    button.className = `peg${isTarget ? " target" : ""}${onPick ? "" : " locked"}`;
    for (const [cls, pegs] of Object.entries(marks)) {
      if (pegs.includes(index)) button.classList.add(cls);
    }
    button.onclick = onPick ? () => onPick(index) : null;
    button.setAttribute("aria-disabled", String(!onPick));
    button.setAttribute("aria-pressed", String((marks.selected || []).includes(index)));
    button.setAttribute(
      "aria-label",
      `Peg ${index + 1}${isTarget ? ", the goal" : ""}: ` +
        (peg.length ? `discs ${peg.join(", ")} from bottom to top` : "empty"),
    );
    name.textContent = isTarget ? `${index + 1} · goal` : String(index + 1);
    stack.textContent = "";
    for (const size of peg) {
      const disc = el("span", "disc", String(size));
      disc.style.setProperty("--size", size);
      stack.appendChild(disc);
    }
  });
}
