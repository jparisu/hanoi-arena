# Getting started

What you can do with the project on your computer, from least to most.

| I want to… | Command |
|---|---|
| 🔧 install it | `pip install -e ".[dev]"` |
| 🎮 play a game | from Python, [below](#play-a-game-from-python) |
| ✅ run the tests | `pytest` |
| 🏆 evaluate the bots | `hanoi-evaluate` |
| 🌐 open the web page locally | [below](#run-the-web-page-locally) |

!!! tip "Just want to play?"
    Nothing to install: the
    [web page](https://jparisu.github.io/hanoi-arena) runs the same Python in your
    browser.

---

## Install the library

It requires Python 3.10 or later.

```bash
git clone https://github.com/jparisu/hanoi-arena
cd hanoi-arena
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

On Windows, the environment is activated with `.venv\Scripts\activate`.

---

## Play a game from Python

### You, move by move

```python
from hanoiarena.game import apply_move, is_solved, legal_moves, new_state

state = new_state([[2, 1], [], []])     # 3 pegs, 2 discs
print(legal_moves(state))               # [(0, 1), (0, 2)]

for move in [(0, 1), (0, 2), (1, 2)]:
    state = apply_move(state, move)
    print(state.pegs, "cost:", state.cost)

print("Solved:", is_solved(state))      # Solved: True
```

An illegal move raises a `ValueError`, and `state` stays as it was.

### A bot, from start to end

```python
from hanoiarena.game import apply_move, is_solved
from hanoiarena.levels import LEVELS, create_state
from hanoiarena.manifest import load_players

registry = load_players()               # reads both players.yaml files
recursive = type(registry.get("recursive"))

for level in LEVELS:                    # easy, medium and hard
    bot = recursive.create(seed=0)      # a new bot for each game
    state = create_state(level, seed=0)
    while not is_solved(state):
        state = apply_move(state, bot.choose_move(state))
    print(level.name, "cost:", state.cost)
```

This loop does not control the time or the errors of the bot. That is what
[`play_game`][hanoiarena.evaluation.play_game] is for: it plays with the rules of the
evaluation and works out the score:

```python
from hanoiarena.evaluation import play_game
from hanoiarena.levels import LEVELS, create_state
from hanoiarena.manifest import load_players

greedy = type(load_players().get("greedy"))
result = play_game(greedy, create_state(LEVELS[0], seed=0))
print(result.result, result.cost, result.optimal, round(result.score, 1))
# solved 37 26 70.3
```

!!! note "`load_players` needs the repository"
    The bots are in the `players/` folder, outside the package. With the `-e` install
    above it always works. If you install only the package, without cloning the
    repository, you have the game but not the bots.

---

## Run the tests

```bash
pytest
```

They check the rules, the levels and the solver; that the reference bots play well; and
that the evaluation survives bots that hang, crash or cheat.

---

## Evaluate the bots locally

```bash
# Every bot, every level
hanoi-evaluate

# Only your bot, on one level
hanoi-evaluate --player my-bot --level hard
```

The results are written to `results/leaderboard.json`, a folder that git ignores: you
cannot commit them by mistake. [Evaluation](evaluation.md) explains the limits, the
score and every option.

---

## Run the web page locally

First prepare the files, then serve the `web/` folder:

```bash
python scripts/build_web.py           # creates web/py.zip and copies the results
python -m http.server -d web 8000     # open http://localhost:8000
```

If you ran `hanoi-evaluate` before, the scoreboard will show your results.

!!! warning "Serve it, do not double-click it"
    With `file://` the browser blocks the downloads and the page does not load.
    Always use a server, even the one-line one above.

!!! note "It needs internet"
    Pyodide, the Python of the browser, is downloaded when you open the page.

---

**Next:** [Player API](../upload-a-bot/player-api.md) — write your first bot.
