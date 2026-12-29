# Hosting

A **web app** is three things: a browser, a URL, and something at the other end
of that URL. This page is about the "something at the other end" — what it can
be, what it costs, and the one distinction that decides everything else.

Get this choice right first. It determines which of the two routes in this
section you take, how you deploy, and what your app is allowed to do.

---

## Static or dynamic

A host is **static** if it only hands out files it already has, unchanged. A
host is **dynamic** if it runs your code on every request.

```mermaid
flowchart LR
    subgraph Dynamic
        direction LR
        B2["browser"] -->|request| S["a process,<br/>running your code"]
        S -->|generated response| B2
    end
    subgraph Static
        direction LR
        B1["browser"] -->|request| F["a folder of files"]
        F -->|the file, as-is| B1
    end
```

Everything follows from that line:

| | Static | Dynamic |
| --- | --- | --- |
| The host does | serve files | run a process |
| Your code runs | in the visitor's browser | on the server |
| Costs | effectively nothing | a machine, always on |
| Goes to sleep | never | on a free tier, yes |
| Can keep a secret | **no** | yes |
| Can write to a database | no | yes |
| Fails when | never, really | the process dies |

!!! warning "Anything you ship to a static site is public"
    Not "hard to find" — public. Every file the browser loads can be read by
    anyone who opens the developer tools, including your JavaScript, your JSON
    and anything you embedded in them. There is no such thing as a hidden API
    key in a static page. If your design needs a secret, you need a dynamic
    host, and then you need to keep the secret out of the repository too.

---

## Interactive does not mean dynamic

The usual mistake is assuming that a page which *does things* needs a server.
It does not. The browser is a capable computer, and a static host is perfectly
happy to hand it a program to run.

This repository's own game page is static. It lets you play a full game of Towers of
Hanoi, checks the moves, measures the time, computes the score, shows how a bot plays
and renders a scoreboard — with no server anywhere. It does it by shipping the **real
Python engine** to the browser through [Pyodide](static-web/pyodide.md), and the
scoreboard by `fetch()`ing a JSON file that an
[automatic workflow](../github/actions.md) generated.

The rule of thumb:

> If everything your app does can happen on the visitor's own machine, and
> everything it needs to read can be a file, it can be static.

A one-player turn-based game fits inside that sentence with room to spare. The rules
are pure functions, the bot is an object that returns a move, and the board is a few
numbers.

---

## Where data lives when there is no database

You will want to store *something* — a scoreboard, a set of results, a saved
game. Without a database, the options in ascending order of effort:

| Where | Survives | Use it for |
| --- | --- | --- |
| **A JSON file in the repository** | forever, and it is versioned | results, leaderboards, anything a job produces |
| **The URL** | as long as the link does | a shareable game state |
| **`localStorage`** | on that one browser, until cleared | a theme, a preference, a draft |
| **In memory** | until reload | the current game |

The first row is the one people underuse. A file committed by a
[workflow](../github/actions.md) is a perfectly good read-only database: it has
history, it is free, and reading it from a static page is one `fetch()`. This
repository's leaderboard is exactly that. It lives on a separate branch, `scores`, so
as not to mix results with code or bypass the protection of `main`, and the deployment
copies it next to the page — see
[The scoreboard](../../game/advanced/scoreboard.md).

None of these options shares data *between different visitors*: that needs a server.

---

!!! note "Whatever you pick, the logic stays in the library"
    The app is a **shell**. It draws the board, reads the clicks and calls your
    package; it never contains a copy of the rules. If the web app knows on
    its own when the game is solved, you have two implementations to keep in sync, and one of them
    will be wrong. See [API](../python-library/api.md).

---

**Next:** [Streamlit](streamlit/index.md) — the Python-only route.

**Also:** [Static web](static-web/index.md) · [GitHub Pages](../github/pages.md)
