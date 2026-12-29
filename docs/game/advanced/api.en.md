# API reference

The public names of the `hanoiarena` package, **generated from the source** by
[mkdocstrings](https://mkdocstrings.github.io/) every time this site is built. When a
docstring changes, this page changes.

| Module | May a submitted bot use it? |
|---|---|
| [`hanoiarena.game`](#the-game) | yes |
| [`hanoiarena.levels`](#the-levels) | yes |
| [`hanoiarena.player`](#the-player-contract) | yes |
| [`hanoiarena.registry` and `hanoiarena.manifest`](#the-registry) | it does not need them |
| [`hanoiarena.evaluation`](#the-evaluation) | **no** |
| [`hanoiarena.solver`](#the-solver) | **no** |

---

## The game

The state and the rules, as pure functions.

::: hanoiarena.game.State
    options:
      show_signature: false
      members: [discs, to_dict]

::: hanoiarena.game.new_state
    options:
      show_signature: false

::: hanoiarena.game
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_docstring_description: false
      members: [state_from_dict, is_legal, legal_moves, move_cost, apply_move, is_solved]

---

## The levels

The levels, and how each game is generated.

::: hanoiarena.levels
    options:
      members: [LEVELS, create_state]

::: hanoiarena.levels.Level
    options:
      show_signature: false

---

## The player contract

The only class a bot implements.

::: hanoiarena.player.Player

---

## The registry

How bots are discovered and looked up by name.

::: hanoiarena.registry.Registry

::: hanoiarena.manifest.load_players

---

## The evaluation

Playing a game within limits, scoring it, and evaluating every bot.

!!! warning "Not for bots"
    Use it to try your bot from another file. A submitted bot may not import it.

::: hanoiarena.evaluation

---

## The solver

The exact solution. The evaluation uses it to score games, and the web page to give
hints.

!!! danger "Not for bots"
    A submitted bot may not import this module: finding good moves is the exercise. An
    automatic check rejects it.

::: hanoiarena.solver
