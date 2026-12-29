# Player API

A bot is **a Python class** that inherits from `Player`. It receives the state of the
game and returns a move. This page explains what it receives, what it must return and
which limits it has.

---

## Start by copying this

A complete bot that already works. It imagines 20 random games and plays the cheapest
of those that solve the puzzle. Save it as `lucky_bot.py`:

```python
from __future__ import annotations

import random

from hanoiarena.game import Move, State, apply_move, is_solved, legal_moves
from hanoiarena.player import Player

ATTEMPTS = 20
MAX_MOVES = 200


class LuckyBot(Player):
    """Imagines random games and plays the cheapest one that solves the puzzle."""

    def __init__(self, seed: int = 0) -> None:
        self._rng = random.Random(seed)
        self._plan: list[Move] = []

    @classmethod
    def create(cls, seed: int) -> LuckyBot:
        return cls(seed)

    @classmethod
    def get_name(cls) -> str:
        return "lucky"

    @classmethod
    def get_authors(cls) -> list[str]:
        return ["your-github-user"]

    @classmethod
    def get_description(cls) -> str:
        return "Imagines 20 random games and plays the cheapest one that solves the puzzle."

    @classmethod
    def get_icon(cls) -> str:
        return "🍀"

    def choose_move(self, state: State) -> Move:
        if not self._plan:
            self._plan = self._make_plan(state)
        return self._plan.pop(0)

    def _make_plan(self, state: State) -> list[Move]:
        games = [self._imagine(state) for _ in range(ATTEMPTS)]
        # Solved games first (False sorts before True), and then the cheapest.
        _, plan = min(games, key=lambda game: (not is_solved(game[0]), game[0].cost))
        return plan

    def _imagine(self, state: State) -> tuple[State, list[Move]]:
        """Play at random for a while, without touching the real one."""
        plan: list[Move] = []
        last_disc = 0
        while not is_solved(state) and len(plan) < MAX_MOVES:
            moves = legal_moves(state)
            # Moving the same disc twice in a row is never useful.
            useful = [move for move in moves if state.pegs[move[0]][-1] != last_disc]
            move = self._rng.choice(useful or moves)
            last_disc = state.pegs[move[0]][-1]
            state = apply_move(state, move)
            plan.append(move)
        return state, plan
```

It solves the three levels, but only gets a decent score on **easy**. Still, it does well what every bot has to do: it plans once, remembers its plan,
respects the limits and uses the seed it is given.

!!! warning "It is a starting point, not a submission"
    Copy the **structure** and write your own strategy in `choose_move`. Submitting
    this bot, or any other that already exists, with different parameters
    [is not accepted](submit-a-player.md#own-work).

### Try it

Create another file next to it, `try_bot.py`, and run it with `python try_bot.py`:

```python
from lucky_bot import LuckyBot

from hanoiarena.evaluation import play_game
from hanoiarena.levels import LEVELS, create_state

for level in LEVELS:
    result = play_game(LuckyBot, create_state(level, seed=0))
    print(f"{level.name:<7} {result.result:<13} cost {result.cost:>5}   "
          f"optimal {result.optimal:>3}   score {result.score:5.1f}   {result.detail}")
```

`play_game` plays with the same rules and the same limits as the official evaluation.
If your bot fails, `result.result` says what happened and `result.detail` says why.

---

## The methods

```mermaid
flowchart LR
    T["🏆 The evaluation"] -->|"state"| B["🤖 Your bot<br/>choose_move"]
    B -->|"(0, 2)"| T
```

There are five required methods, which say **who you are** and **play**, and an
optional one:

| Method | Returns | What it is |
|---|---|---|
| `get_name()` | `str` | your name, **unique** among all the bots, ignoring case |
| `get_authors()` | `list[str]` | a non-empty list of authors; a GitHub user name is enough |
| `get_description()` | `str` | one or two sentences about your *strategy* |
| `get_icon()` | `str` | **one** emoji, shown next to your name |
| `choose_move(state)` | `tuple[int, int]` | the move: `(from peg, to peg)` |
| `create(seed)` | your bot | *optional*: builds the bot for one game |

The first four are `@classmethod` because the evaluation, the web page and the docs
need to show a bot **without building it**.

!!! note "Python does not let you forget any"
    The five required ones are abstract. If one is missing, Python says so when the
    bot is created, with a message like this one:

    ```text
    TypeError: Can't instantiate abstract class MyBot without an
               implementation for abstract method 'get_name'
    ```

---

## What you receive: `state`

A [`State`][hanoiarena.game.State] object with **all** the information about the
game:

| Field | Type | What it is |
|---|---|---|
| `state.pegs` | tuple of tuples | the discs of each peg, **from bottom to top** |
| `state.target` | `int` | the peg where the tower must end |
| `state.cost` | `int` | what you have paid so far: moving a disc costs its size |
| `state.moves` | `int` | the moves you have made |
| `state.discs` | `int` | how many discs there are |

```python
from hanoiarena.game import new_state

state = new_state([[4, 3], [1], [2], []])

len(state.pegs)      # 4: how many pegs there are
state.pegs[0]        # (4, 3): disc 4 at the bottom and disc 3 on top
state.pegs[0][-1]    # 3: the top disc, the only one that can move
state.pegs[3]        # (): an empty peg
state.target         # 3: the last peg
```

The state is **immutable**: it cannot be changed by mistake. To explore what would
happen, use `apply_move`, which returns a new state.

You never receive a game that is already solved.

---

## What you return: the move

A tuple of two integers, `(from peg, to peg)`:

```python
return (0, 2)        # the top disc of peg 0 goes to peg 2
```

It is legal if both pegs exist and are different, the first one is not empty, and the
second one is empty or its top disc is **larger**. `hanoiarena.game.is_legal` is what
decides it. An illegal move ends the game unsolved.

---

## Functions you can use

They are in `hanoiarena.game`. There is no need to write them again:

| Function | What for |
|---|---|
| `legal_moves(state)` | the list of legal moves |
| `is_legal(state, move)` | check a move |
| `move_cost(state, move)` | how much a move costs |
| `apply_move(state, move)` | the **new** state after the move, with its cost added |
| `is_solved(state)` | `True` if the whole tower is on the target |

`hanoiarena.levels` is allowed too: it generates games to practise with.

!!! danger "What you may not import"
    `hanoiarena.solver`, `hanoiarena.evaluation` or anything from `players`. The
    solver already knows the answer, and the other bots are somebody else's work. An
    automatic check rejects it. Your test file may use `hanoiarena.evaluation`; the
    file of the bot may not.

---

## One game, one bot

The evaluation calls `create(seed)` once per game, and that same instance plays **the
whole game**. So you can plan on the first move and keep the plan in `self`, as the
example does. When the game ends the instance disappears: nothing can be passed on to
the next one.

By default, `create(seed)` does `cls()` and ignores the seed. Override it if your bot
uses randomness or needs parameters:

```python
@classmethod
def create(cls, seed: int) -> LuckyBot:
    return cls(seed)
```

With the seed, the same game comes out the same twice, and you can repeat a failure
to understand it.

---

## The limits

| Limit | Value | What it covers |
|---|---|---|
| Per move | **1 s** | each call to `choose_move`, the first one included |
| Construction | **1 s** | `create(seed)` |
| Total | **30 s** | the whole game |

!!! warning "Leave some margin"
    The official time is measured on GitHub's servers, which are usually slower and
    more variable than your laptop. A bot that takes 0.9 s per move on your machine is
    in danger.

### How a game can end { #results }

| `result` | What happened | Is it a failure? |
|---|---|---|
| `solved` | you solved it | no |
| `move_timeout` | one move took too long | **yes** |
| `total_timeout` | the whole game took too long | no: it is only a weak strategy |
| `illegal_move` | you returned something that is not a legal move | **yes** |
| `error` | `choose_move` raised an exception, or the process died | **yes** |
| `build_timeout` | `create` took too long | **yes** |
| `build_error` | `create` raised an exception | **yes** |

Only `solved` gives points. The others are worth 0 in **that** game, and the
evaluation goes on. A bot with failures is not merged; one that does not solve every
game can be.

---

## Common mistakes

| Mistake | What happens | Solution |
|---|---|---|
| Storing visited **states** | the cost changes and they never repeat: the search does not end | store `state.pegs` ([why](../rules.md#remember-positions)) |
| Walking in circles between the same positions | `total_timeout` | remember where you have been, or plan |
| Planning again on every move | `total_timeout`: 200 moves of 0.2 s are already 40 s | plan once and keep the plan |
| Trying only the **easy** level | it fails with 4 pegs or with a random start | try the three levels, as `try_bot.py` does |
| Reading `state.pegs[i][-1]` of an empty peg | `IndexError`, that is, `error` | check first that it is not empty |
| Trying to solve the game in `create` | there you only receive the seed, not the game | do it in the first `choose_move` |

---

**Next:** [Submit a player](submit-a-player.md) — the rules and the pull request,
step by step.
