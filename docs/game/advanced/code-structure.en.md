# Code structure

The repository has **seven places to look**. Everything else hangs off them.

```text
hanoi-arena/
├── src/hanoiarena/    the package: rules, levels, player API, evaluation
├── players/           one .py file per bot
│   ├── builtin/       the three reference bots
│   └── custom/        the bots submitted by pull request
├── web/               the web page (Pyodide and a little JavaScript)
├── scripts/           build_web.py, which prepares the page
├── docs/              this documentation (MkDocs + Material)
├── tests/             the tests (pytest)
└── .github/           the automatic actions and the templates
```

The results are **not** in `main`: they live in the branch
[`scores`](evaluation.md#how-it-is-published), which holds only scores.

---

## Inside the package

| Module | What it does |
|---|---|
| `game.py` | the state and the rules: `State`, `legal_moves`, `apply_move`, `is_solved` |
| `levels.py` | the levels, and how the game of each one is generated |
| `player.py` | the abstract `Player` class, [the API that bots implement](../upload-a-bot/player-api.md) |
| `manifest.py` | reads the `players.yaml` files and loads the bots they admit |
| `registry.py` | the catalogue of loaded bots; it rejects repeated names |
| `solver.py` | the exact solution. Only for scoring and hints: **bots may not use it** |
| `evaluation.py` | plays the games within limits, scores them and writes the results |

---

## The reference bots

| Bot | Strategy | What it is for |
|---|---|---|
| 🎲 `random` | a random legal move | the minimum to beat |
| 🐿️ `greedy` | looks one move ahead and avoids repeated positions | a naive heuristic: it works in small games |
| 🪆 `recursive` | the textbook recursion, as if there were only 3 pegs | perfect with 3 pegs, wasteful with 4 |

There is deliberately **no perfect bot**. Playing well with 4 pegs is the
[open challenge](../rules.md#how-large-is-the-game).

---

## How the pieces fit

```mermaid
flowchart TB
    game["game.py<br/>rules"] --> levels["levels.py<br/>levels"]
    game --> players["players/*/*.py<br/>the bots"]
    abc["player.py<br/>abstract Player class"] --> players
    game --> solver["solver.py<br/>optimal cost"]
    players --> loader["manifest.py + registry.py"]
    levels --> evaluation["evaluation.py"]
    loader --> evaluation
    solver --> evaluation
    evaluation --> json["leaderboard.json"]
    loader --> glue["webglue.py"]
    levels --> glue
    solver --> glue
    glue --> browser["the browser, with Pyodide"]
    json --> browser
```

---

## Four design decisions

| Decision | Why |
|---|---|
| **The state holds everything and is immutable** | a bot receives a single object, and can explore futures from it without spoiling the real game |
| **The time limits live in the evaluation**, not in the game or the bot | the contract of a bot is still a single method, and a person can play with another limit or with none |
| **The solver is separate from the bots** | scoring needs the optimal cost, but finding it is the exercise. A test checks that no submitted bot imports it |
| **Bots are admitted in an explicit manifest**, the folder is not scanned | the reviewer sees in a single diff the file and the entry that admits it, and nobody's code runs just because it is there |

---

**Next:** [Evaluation](evaluation.md) — which games are played, with which limits, and
how they are scored.
