# Contributing to Hanoi Arena

Thanks for your interest! The main way to contribute is by **adding a new bot**
(a *player*) through a Pull Request.

> **The full, worked guide lives in the docs:**
> [Submit a player](https://hanoi-arena.readthedocs.io/en/latest/en/game/upload-a-bot/submit-a-player/)
> — every step, with copy-pasteable code.
>
> This page is the short version.

## The upload mechanism is the Pull Request

There is no separate upload form. You **fork the repo, add your player file,
register it in the manifest, and open a PR**. CI checks your player, and a
maintainer reads it, reviews it and merges it. After the merge, the evaluation
runs and the scoreboard is updated without anyone doing anything else.

## Add a player in 4 steps

1. **Fork & clone**, then create a branch.

2. **Add your player file** at `players/custom/<your_bot>.py`. It must subclass
   `hanoiarena.player.Player`, declare its identity (`get_name`, `get_authors`,
   `get_description`, `get_icon`) and implement
   `choose_move(self, state) -> (from_peg, to_peg)`. Copy
   [`players/builtin/random.py`](players/builtin/random.py) as a template, or the
   minimal example from the
   [Player API docs](https://hanoi-arena.readthedocs.io/en/latest/en/game/upload-a-bot/player-api/).

3. **Register it** — add exactly one entry to
   [`players/custom/players.yaml`](players/custom/players.yaml):

   ```yaml
     - file: my_bot.py
       class: MyBot
   ```

4. **Verify locally**, then open the PR:

   ```bash
   pip install -e ".[dev]"
   ruff check players/custom              # CI checks these three
   mypy players/custom/my_bot.py
   pytest tests/test_custom_players.py
   hanoi-evaluate --player my_bot         # the score of your player
   ```

   In the last line, `my_bot` is the name returned by `get_name`. The tests say
   whether your player *works*; only the evaluation says whether it is *good*, and it
   is stricter with the time.

## Rules your player must follow

- **Return a legal move**: `(from_peg, to_peg)`, with pegs numbered from 0. The top
  disc of `from_peg` moves, and it cannot rest on a smaller one. An illegal move
  ends the game with a score of 0.
- **Play every level**: 3 or 4 pegs, any number of discs and any start.
- **Declare a unique name.** CI rejects a name used by any other player, submitted
  or built-in. Upper and lower case count as the same.
- **Write your own strategy.** You may not import `hanoiarena.solver`,
  `hanoiarena.evaluation` or another player. CI checks it.
- **No external dependencies** beyond the standard library and `hanoiarena`.
- **No network, filesystem, or subprocess access.**
- **Be fast enough.** In each game a player has 1 second to be created, 1 second
  for each move and 30 seconds in total, *measured on GitHub's runners*, which may
  be slower than your laptop. Passing a limit ends the game with a score of 0.

One instance of your player plays a whole game, so it may compute a plan once and
remember it. `state` is immutable: you can keep it and explore from it safely.

## Acceptance criteria (what the maintainer checks)

A PR is merged only if it passes **all** of these:

1. **Design** — one file in `players/custom/`, one entry in the manifest, minimal
   and readable.
2. **Correctness** — CI is green: unique name, legal moves, no errors and no move
   over its time limit. Not solving a game is allowed, but it scores 0.
3. **No malware** — the reviewer reads the code. No obfuscation, no
   network/file/subprocess/`eval`/`exec`, no attempts to read secrets or escape
   the sandbox. Anything suspicious is rejected on sight.

## Contributing to the library itself

Bug fixes and improvements to the engine, docs, or web app are welcome too. Open
an issue to discuss larger changes first. Please run `ruff check .`, `mypy`
and `pytest` before opening a PR.

## Code of Conduct

By participating you agree to the
[Code of Conduct](CODE_OF_CONDUCT.md).
