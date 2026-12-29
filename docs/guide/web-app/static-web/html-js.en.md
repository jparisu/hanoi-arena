# HTML, CSS and JavaScript

A web page is three languages with three jobs, and keeping them apart is most of
what "well built" means:

| | Is | Lives in |
| --- | --- | --- |
| **HTML** | the content and its structure | `index.html` |
| **CSS** | the appearance | `style.css` |
| **JavaScript** | the behaviour | `app.js` |

Three files, three concerns. Inline `style="…"` attributes and `onclick="…"`
handlers work, and they are how a page becomes unmaintainable by week three.

---

## The smallest page that works

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>My game</title>
    <link rel="stylesheet" href="style.css" />
  </head>
  <body>
    <h1>My game</h1>
    <div id="board"></div>
    <button id="new-game">New game</button>

    <script src="app.js"></script>
  </body>
</html>
```

Three details in there are not decoration:

- **`<meta name="viewport">`** is what makes the page usable on a phone. Without
  it, a mobile browser renders at desktop width and scales down.
- **`id` attributes** are the handles JavaScript uses. Give one to anything the
  script needs to find.
- **`<script>` at the end of `<body>`** runs after the elements above it exist.
  A script in `<head>` runs first and finds nothing.

---

## The DOM, in four calls

The browser turns your HTML into a tree of objects — the **DOM** — that
JavaScript can read and change. That is the whole cycle of a static page:

```mermaid
flowchart LR
    H["📄 HTML<br/>the structure"] --> D["🌳 DOM<br/>the in-memory tree"]
    D --> J["⚡ JavaScript<br/>reads and changes it"]
    J --> D
    C["🎨 CSS"] --> D
```

The **DOM** is the browser's live object model of the page. Changing it changes
what is on screen, immediately. You need almost none of its surface:

```js
const status = document.getElementById("status");      // find one element
const pegs = document.querySelectorAll(".peg");        // find many, by CSS selector

status.textContent = "12 s left";                      // set text, safely
status.classList.toggle("urgent", secondsLeft <= 10);  // add/remove a class

document.getElementById("new-game")
        .addEventListener("click", () => newGame());   // react to something
```

`textContent` over `innerHTML` is a habit worth forming: `textContent` writes
text, `innerHTML` parses markup, and the second one turns any string you did not
write yourself into a way to inject HTML into your page. The danger is not
theoretical: the name and description of a bot are written by whoever submits it, and a
shared link can be written by anyone. This repository never puts data into `innerHTML`;
all the text that comes from outside goes through `textContent`, via the helper below.

**Build elements, do not concatenate strings.** A small helper pays for itself
within an hour. This is the one in
[`web/js/core.js`](https://github.com/jparisu/hanoi-arena/blob/main/web/js/core.js):

```js
const el = (tag, cls, txt) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (txt != null) e.textContent = txt;
  return e;
};
```

---

## Loading data without a backend

A static page cannot query a database, but it can read a file that is sitting
next to it:

```js
async function loadScoreboard() {
  const resp = await fetch("leaderboard.json", { cache: "no-store" });
  if (resp.status === 404) {
    showMessage("No leaderboard yet. It appears after the first run of the Evaluation workflow.");
    return;
  }
  if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
  renderScoreboard(await resp.json());
}
```

That is the whole mechanism behind this project's scoreboard: a
[workflow](../../github/actions.md) evaluates the bots and stores `leaderboard.json` on
the `scores` branch, the deployment copies it next to the page, and the page fetches it.
Read-only, versioned, free, and no server involved.

The **404** case is handled apart because it is not an error: in a project that has just
been published, nothing has been evaluated yet. Any other failure is one, and is shown
with its message. If both say "no data yet", a broken file goes unnoticed for weeks.

`{ cache: "no-store" }` matters more than it looks. Without it a browser will
happily serve you yesterday's copy of a file that a workflow updated an hour
ago, and you will spend an afternoon debugging an evaluation that ran correctly.

!!! warning "Everything you ship is public"
    There is no private half of a static site. Your JavaScript, your JSON and
    anything embedded in them can be read by any visitor with the developer
    tools open. Never put a token, a password or an answer key in a file the
    browser downloads. If you need a secret, you need a server — see
    [Hosting](../hosting.md).

---

## A time limit per move

A person's clock lives in the page. This is the one in this repository, in
[`web/js/play.js`](https://github.com/jparisu/hanoi-arena/blob/main/web/js/play.js):

```js
function tick() {
  const spent = now() - G.since;
  if (G.limitMs !== null && spent > G.limitMs) return timeOut();
  renderClock();
  G.timer = setTimeout(guard("Clock", tick), CLOCK_TICK_MS);
}
```

`now()` is `performance.now()`, and `G.since` the instant the move started. Four details
make it work:

- **Subtract instants, do not count ticks.** A browser delays the timers of a tab in the
  background; a counter that adds one per tick falls behind.
- **Check it again when the move arrives.** A late move can come in between two ticks.
- **The first move counts too.** Until **Start** is pressed, the board is covered.
  Otherwise anyone can think through the whole game before the clock starts.
- **The limit is data.** Here it is 60 seconds that can be changed, and `null` means no
  limit.

---

## Keeping it readable as it grows

No framework. React, Vue and Svelte are good tools that all want a build step, a
`node_modules`, and a second toolchain in a project whose real language is
Python. For a game UI, plain files are enough, and they are still enough at a
thousand lines if you split them.

This repository's page is about 2,000 lines and has no build step for the
JavaScript at all. What keeps it readable:

**One file per screen.** [`web/js/`](https://github.com/jparisu/hanoi-arena/tree/main/web/js)
holds `core.js` (helpers everything uses), then `play.js` and `scoreboard.js` — one
screen each — and `main.js`, which boots and wires them. The other two screens, the menu
and *About*, are just HTML.

**HTML partials.** Each screen's markup is its own file under
`web/screens/`, fetched and injected at boot:

```js
const parts = await Promise.all(
  SCREENS.map(async (name) => {
    const resp = await fetch(`screens/${name}.html`, { cache: "no-store" });
    if (!resp.ok) throw new Error(`screens/${name}.html → HTTP ${resp.status}`);
    return resp.text();
  }),
);
host.innerHTML = parts.join("\n");
```

Four screens in one `index.html` is an awkward file to edit. Four files, injected into
one page, are still a single page, so the Python engine boots once instead of once per
screen. Here `innerHTML` is correct: these are files of the repository itself, not data.

**One shared renderer.** The board is drawn by a single function in `core.js`,
`paintBoard(container, state, { discs, onPick, marks })`, always from the state. The
same one serves a person's game, a bot's game and a replay: without `onPick`, the board
is read-only. Two copies of a board renderer diverge; one copy cannot.

---

## Failing loudly

A static page has no server log. When something throws, the default outcome is a
button that does nothing and a user with no idea why — the least debuggable bug
report there is.

Two habits fix it, and both are in this repository's
[`main.js`](https://github.com/jparisu/hanoi-arena/blob/main/web/js/main.js):

```js
// 1. Nothing escapes silently.
window.addEventListener("error", (e) => showFatal("Unexpected error", e.error || e.message));
window.addEventListener("unhandledrejection", (e) => showFatal("Unexpected error", e.reason));

// 2. One broken step cannot disarm the others.
function step(label, fn) {
  try {
    fn();
    return true;
  } catch (err) {
    showFatal(`Could not set up ${label}`, err);
    return false;
  }
}
```

The second one is the subtler win. Wiring every handler in one straight line
means an exception halfway through leaves the *later* buttons with no handler at
all — and those buttons then fail in a way that points nowhere near the cause.

---

## Running it locally

Serve the folder. Do not open the file.

```console
$ python -m http.server -d web 8000
# then open http://localhost:8000
```

Double-clicking `index.html` gives you a `file://` URL, and on `file://` the
browser blocks `fetch()` for security reasons. Your page will load, look
correct, and silently fail to read any of its data — a confusing failure with a
one-line fix.

---

**Next:** [Python in the browser](pyodide.md) — running your package client-side, so the rules are never written twice.

**Also:** [GitHub Pages](../../github/pages.md) · [The web app](../../../game/advanced/web.md)
