# The web page

The [live page](https://jparisu.github.io/hanoi-arena) is a **static site** served by
GitHub Pages. It loads [Pyodide](https://pyodide.org) (Python compiled for the browser)
and runs **the same** Python code as the evaluation: the rules, the score and the bots.

!!! quote "One source of truth"
    The rules are **never** rewritten in JavaScript. JavaScript only draws the pegs,
    handles the clicks and keeps the clock.

The page is in English. It has a menu and three screens: **Play** to play,
**Scoreboard** for the ranking, and **About** with a summary of the rules.

---

## Play

1. Choose a level (**easy**, **medium**, **hard**), or **custom** to decide the pegs,
   the discs and the start yourself: the tower, a random one or any position you like.
   If the start is random, the **seed** decides which one.
2. Choose who plays: you or any bot.
3. Press **Start**. The discs are hidden until then, because the clock covers the first
   move too.
4. Press the peg to take a disc from, and then the peg to put it on. The keys `1` to `4`
   also work, and `Esc` to cancel.

| | What it offers | Detail |
|---|---|---|
| ↩ | **Undo** | takes back the last move and marks the game as played with help |
| 💡 | **Hint** | shows an optimal move, and also marks it |
| 🤖 | **Watch a bot** | with pause, step by step, and the speed you choose |
| ⏪ | **Timeline** | look again at any moment of the game |
| 🔗 | **Share** | a link to the same game for somebody else to try, or to the replay of your moves |

At the end you see the score, your cost, the optimal cost and the time per move. The
optimal cost does not appear earlier, because it would be a clue.

In **custom** you can choose up to 10 discs with 3 pegs and up to 8 with 4. With more
discs and 4 pegs, the optimal cost could not be computed in a reasonable time.

!!! note "Pegs are counted differently"
    On the page they go from **1** to 4, which is natural for a person. In Python they
    go from **0** to 3. The move `(0, 2)` is "peg 1 → 3" on the page.

---

## The time { #the-time }

| Who plays | Limits |
|---|---|
| **A person** | 60 seconds per move, the first one included. You can change it or remove the limit |
| **A bot** | the same as in the [evaluation](evaluation.md#the-limits): 1 s per move, 1 s to be built and 30 s in total |

If you run out of time, the game ends unsolved. Taking back a move does not restart the
clock.

!!! warning "In the browser, the limit of a bot is checked afterwards"
    The browser cannot interrupt a bot while it thinks. It looks at the clock **when the
    bot answers**: if it took too long, the game ends. But if a bot never answers, the
    page freezes and has to be closed.

    Besides, Python is slower in the browser: a bot that barely fits may run out of time
    here and not in the evaluation. The one that counts is the evaluation, which can stop
    a bot.

---

## How it loads

```mermaid
flowchart LR
    Z["🔨 build_web.py<br/>→ py.zip"] --> P["🐍 Pyodide<br/>boots"]
    P --> U["📦 unpacks<br/>and imports"]
    U --> G["🔌 webglue.init()<br/>loads the bots"]
    G --> J["🖱️ window.HANOI<br/>called by the JavaScript"]
```

1. `scripts/build_web.py` bundles the library, the `players/` folder and the bridge
   `webglue.py` into `web/py.zip`.
2. In the browser, `pyodide-bootstrap.js` boots Pyodide, downloads `py.zip`, unpacks it
   and imports `webglue`.
3. `webglue.init()` reads the manifests and loads the bots.
4. The page calls `window.HANOI` for every move, hint and score.

Only **JSON texts** travel between Python and JavaScript. A state is the result of
[`State.to_dict()`][hanoiarena.game.State.to_dict] and a move is a list `[from, to]`.

Shared links carry only the recipe of the game and the moves. Python checks them and
plays them again one by one: nobody can make up a score by changing the link.

---

## The scoreboard

The **Scoreboard** screen downloads [`leaderboard.json`](scoreboard.md) and shows it. It
does not play any game: the results come from the evaluation that runs on GitHub. The
games of people are not saved anywhere.

---

**Next:** [API reference](api.md) — every public name, generated from the source.
