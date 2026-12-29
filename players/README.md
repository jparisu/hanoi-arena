# `players/` — the admitted players

Every Hanoi Arena player is a single `.py` file that subclasses
[`hanoiarena.player.Player`](../src/hanoiarena/player.py) and is admitted through a
manifest. There are two directories, each with its own manifest:

| Directory | Manifest | Holds |
|-----------|----------|-------|
| [`builtin/`](builtin/) | [`builtin/players.yaml`](builtin/players.yaml) | the reference bots that ship with the project |
| [`custom/`](custom/) | [`custom/players.yaml`](custom/players.yaml) | every player submitted by pull request |

A submission goes in `custom/` and touches nothing else, so it cannot change the
reference bots. Two submissions open at the same time both add a line at the end
of `custom/players.yaml`: the second one to be merged has to solve a small
conflict, keeping both entries.

A name must be unique across both directories, ignoring case. CI rejects a
duplicate.

## The reference bots

| File | Class | Name | Strategy |
|------|-------|------|----------|
| [`builtin/random.py`](builtin/random.py) | `Random` | 🎲 `random` | any legal move, at random: the baseline |
| [`builtin/greedy.py`](builtin/greedy.py) | `Greedy` | 🐿️ `greedy` | a naive heuristic that looks one move ahead; it solves only small games |
| [`builtin/recursive.py`](builtin/recursive.py) | `Recursive` | 🪆 `recursive` | the textbook recursion: perfect with 3 pegs, wasteful with 4 |

There is deliberately **no perfect bot**: playing well with 4 pegs is the open
challenge.

## Add your own

Copy [`builtin/random.py`](builtin/random.py) into `custom/`, rename the class,
declare your own name, implement `choose_move`, add one entry to
[`custom/players.yaml`](custom/players.yaml), and open a Pull Request. A player may
not import the solver or another player: the strategy must be your own.

The step-by-step walkthrough, with the code to copy and the acceptance criteria,
is in the docs: **[Submit a player](https://hanoi-arena.readthedocs.io/en/latest/en/game/upload-a-bot/submit-a-player/)**
(short version: [CONTRIBUTING.md](../CONTRIBUTING.md)).
