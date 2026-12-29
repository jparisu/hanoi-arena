# Hanoi Arena 🎯

[![Tests](https://github.com/jparisu/hanoi-arena/actions/workflows/tests.yml/badge.svg)](https://github.com/jparisu/hanoi-arena/actions/workflows/tests.yml)
[![Evaluation](https://github.com/jparisu/hanoi-arena/actions/workflows/evaluation.yml/badge.svg)](https://github.com/jparisu/hanoi-arena/actions/workflows/evaluation.yml)
[![Docs](https://readthedocs.org/projects/hanoi-arena/badge/?version=latest)](https://hanoi-arena.readthedocs.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

### ▶️ &nbsp;[**Play it now**](https://jparisu.github.io/hanoi-arena) &nbsp;·&nbsp; 📚 &nbsp;[**Read the docs**](https://hanoi-arena.readthedocs.io/en/latest/en/) &nbsp;·&nbsp; 🚀 &nbsp;[**Submit your own bot**](https://hanoi-arena.readthedocs.io/en/latest/en/game/upload-a-bot/submit-a-player/)

<sub>The documentation is published in English and Spanish — use the language switcher in its header.</sub>

---

A complete, self-contained project built entirely on GitHub, centered on the
**Towers of Hanoi**, a puzzle for one player:

- 🐍 a **Python library** — a game engine, a clean player API, three reference
  bots, and an evaluation that survives a bot that crashes or hangs;
- 🌐 a **static web page** — [**jparisu.github.io/hanoi-arena**](https://jparisu.github.io/hanoi-arena) —
  where you solve the puzzle yourself or watch any bot do it, running the *actual
  Python code in the browser* via **Pyodide**;
- 🏆 an **automatic evaluation** (GitHub Actions) that makes every bot play the
  same games and publishes a ranked scoreboard. The results live in the branch
  [`scores`](https://github.com/jparisu/hanoi-arena/tree/scores);
- 📚 **documentation** — [**hanoi-arena.readthedocs.io**](https://hanoi-arena.readthedocs.io/en/latest/en/) —
  in English and Spanish, in two parts: **The game**, the reference manual of
  this repository (including how an outsider [submits a new bot by Pull
  Request](https://hanoi-arena.readthedocs.io/en/latest/en/game/upload-a-bot/submit-a-player/)),
  and the **Guide** to Git, GitHub, Python packaging, web apps and
  documentation.

The game rules and the bots are written **once, in Python**, and that exact code
runs both in the evaluation (CI) and live in the browser (Pyodide). The rules are
**never** re-implemented in JavaScript.

## The game

A tower of discs of different sizes must end, complete, on the **last peg**. Only
the top disc of a peg can move, and a disc never rests on a smaller one.

Moving a disc costs its size. **The aim is to pay as little as possible.**

| Level | Pegs | Discs | Start |
|-------|------|-------|-------|
| `easy` | 3 | 4 | full tower on the first peg |
| `medium` | 4 | 6 | full tower on the first peg |
| `hard` | 4 | 7 | each disc on a random peg |

Full rules: see the
[docs](https://hanoi-arena.readthedocs.io/en/latest/en/game/rules/).

## Install & play locally

```bash
git clone https://github.com/jparisu/hanoi-arena
cd hanoi-arena
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Run the tests
pytest

# Evaluate every bot and write results/leaderboard.json (ignored by Git)
hanoi-evaluate
```

A game scores `100 * optimal cost / cost paid`, or 0 if it is not solved. The total
score is the average of the three levels. More in the
[evaluation docs](https://hanoi-arena.readthedocs.io/en/latest/en/game/advanced/evaluation/).

Play a game in Python:

```python
from hanoiarena import game
from hanoiarena.levels import LEVELS, create_state
from hanoiarena.manifest import load_players

bot = load_players().get("recursive")

state = create_state(LEVELS[0])  # the easy level
while not game.is_solved(state):
    move = bot.choose_move(state)
    print(state.pegs, "->", move)
    state = game.apply_move(state, move)

print("cost:", state.cost)
```

## Run the web app locally

The web page loads the shared Python via Pyodide. Assemble the site assets, then
serve the folder:

```bash
python scripts/build_web.py          # copies the package + players into web/py.zip
python -m http.server -d web 8000    # open http://localhost:8000
```

## The reference players

Three bots registered in
[`players/builtin/players.yaml`](players/builtin/players.yaml), evaluated like any
other:

| Name | Strategy | Strength |
|------|----------|----------|
| `random` | any legal move, at random | the baseline |
| `greedy` | looks one move ahead and avoids visited positions | weak with 4 pegs |
| `recursive` | the textbook recursion | perfect with 3 pegs, wasteful with 4 |

There is deliberately **no perfect bot**: playing well with 4 pegs is the open
challenge.

## Add your own bot (by Pull Request)

1. Copy [`players/builtin/random.py`](players/builtin/random.py) to
   `players/custom/<your_bot>.py`.
2. Subclass [`Player`](src/hanoiarena/player.py), fill in `get_name` / `get_authors` /
   `get_description` / `get_icon`, and implement
   `choose_move(state) -> (from_peg, to_peg)`.
3. Add one entry to
   [`players/custom/players.yaml`](players/custom/players.yaml) — just `file`
   and `class`.
4. Open a PR — CI checks the bot. One that fails, hangs, or reuses the name of
   another bot cannot be merged.

Full guide: [CONTRIBUTING.md](CONTRIBUTING.md) ·
[docs](https://hanoi-arena.readthedocs.io/en/latest/en/game/upload-a-bot/submit-a-player/).

## Repository layout

```
src/hanoiarena/   game engine, levels, solver, Player API, manifest loader, evaluation
players/builtin/  the reference bots, and the manifest admitting them
players/custom/   submitted bots, and the manifest admitting them
scripts/          build_web.py, which assembles the web page
web/              GitHub Pages site (Pyodide + thin JS UI)
docs/game/        the reference manual of this repository, in English and Spanish
docs/guide/       the Guide: Git, GitHub, Python packaging, web apps, documentation
tests/            pytest suite
.github/          workflows, templates, and notes for maintainers
```

## License

[MIT](LICENSE).
