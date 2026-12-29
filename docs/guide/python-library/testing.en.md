# Testing

Tests are code that checks your code. They are what let you change a library with
confidence: if a change breaks something, a test catches it immediately instead
of a user finding out later. This page explains why they matter, how the
`tests/` folder is organized, how to write and run them with **pytest**, and how
they become an automatic gate on every pull request.

---

## Why unit tests

A **unit test** exercises one small piece of the library in isolation and asserts
that it behaves as expected. Their real value shows up over time:

| What you get | What that means on an ordinary Tuesday |
|---|---|
| 🛡️ **Regressions caught** | you change how `solver.py` computes the optimal cost and know at once whether you broke the scores that depend on it |
| 🔧 **Refactoring without fear** | you can rewrite the internals of the [API](api.md) freely: a passing suite proves the public behavior is unchanged |
| 📖 **Documentation** | a test is an executable example of how a function is meant to be called and what it should return |
| 🤝 **Teamwork** | you trust a teammate's pull request without re-reading all of it, because the checks are green |

The cost is small and paid once; the benefit compounds every time the code
changes.

---

## The `tests/` structure

Tests live in a top-level `tests/` folder, kept out of the shipped package (see
[Organization](organization.md)). The suite **mirrors the source**: each part of
the library has a matching `test_*.py` file, so it is obvious where a test lives
and where one is missing.

```text
tests/
├── test_game.py            # the rules: legal moves, apply, end of the game
├── test_levels.py          # the levels and the starting positions
├── test_solver.py          # the optimal cost
├── test_players.py         # the reference players
├── test_custom_players.py  # every submitted bot honors the contract
├── test_manifest.py        # players.yaml is loaded and validated correctly
├── test_evaluation.py      # it survives hanging, crashing, cheating bots
└── test_web*.py            # the browser bridge and the files of the page
```

`test_game.py` pairs with `src/hanoiarena/game.py`, `test_evaluation.py` with
`src/hanoiarena/evaluation.py`. One source module, one test module: that pairing is
the whole convention.

Two naming conventions let pytest **discover** tests automatically, with no
registration:

- test *files* are named `test_*.py`,
- test *functions* are named `test_*`.

The simplest shape — call the thing, then assert something about it:

```python
# tests/test_game.py
from hanoiarena import game
from hanoiarena.game import is_legal, new_state

def test_a_disc_cannot_rest_on_a_smaller_one():
    state = new_state([[2], [1], []])
    assert not is_legal(state, (0, 1))
    assert is_legal(state, (1, 0))


def test_solved_only_on_the_target_peg():
    assert game.is_solved(new_state([[], [], [2, 1]]))
    assert not game.is_solved(new_state([[], [2, 1], []]))
    assert game.is_solved(new_state([[], [2, 1], []], target=1))
```

Each function tests one fact, and its name says what that fact is — so a failure
report reads like a sentence:
`test_a_disc_cannot_rest_on_a_smaller_one failed`.

---

## Writing and running tests with `pytest`

[pytest](https://docs.pytest.org/) is the de-facto standard test runner for
Python. Install it via the `dev` extra and run the whole suite with one word:

```bash
pip install -e ".[dev]"
pytest
```

!!! tip "Install the package before testing it"
    The package lives under `src/`, which Python does not search by default, so a
    bare `pytest` on a fresh clone fails with `No module named 'hanoiarena'`. The
    editable install (`pip install -e .`) is what puts it on the path — and it
    means the tests run against the library exactly as a user receives it. Parts
    of the project that are *not* installed packages, like `players/` and `web/`,
    are put on the path by `conftest.py`.

```console
$ pytest -q tests/test_game.py
.........................................                                [100%]
41 passed in 0.04s
```

The everyday features you will reach for:

- **Assertions.** Plain `assert` statements — pytest rewrites them to show the
  actual values on failure, so you rarely need anything else.
- **Parametrization.** Run the same test over many inputs with
  `@pytest.mark.parametrize`, instead of copy-pasting. This project uses it to
  make each reference player play on *every* level:

    ```python
    @pytest.mark.parametrize("cls", [Random, Greedy, Recursive])
    @pytest.mark.parametrize("level", LEVELS, ids=lambda lv: lv.name)
    def test_reference_players_solve_every_level(cls, level):
        result = play_game(cls, create_state(level, 1), seed=1, use_subprocess=False)
        assert result.result == SOLVED, result.detail
    ```

    Three players times three levels are 9 tests written once. If one fails, its
    name says which player and which level.

- **Fixtures.** Reusable setup shared across tests (a sample document, a temporary
  file), declared once and requested by name.
- **Running a subset** while you focus on one area:

    ```bash
    pytest tests/test_game.py              # one file
    pytest -k hung                         # tests whose name contains "hung"
    pytest -x                              # stop at the first failure
    ```

!!! tip "Test behavior, not implementation"
    Assert on what a function *returns or does*, not on how it does it. Then your
    tests keep passing through internal refactors and only fail when behavior
    actually changes — which is the whole point.

---

## Testing a contract other people implement

When your library defines an interface that outsiders fill in
(see [API § Designing a plug-in API](api.md#designing-a-plug-in-api)), the most
valuable tests are the ones that check **every** implementation against the same
rules. In this project, each submitted bot plays on every level:

```python
# tests/test_custom_players.py
@pytest.mark.parametrize("level", LEVELS, ids=lambda level: level.name)
@pytest.mark.parametrize("name", CUSTOM_NAMES)
def test_plays_every_level_without_failing(name, level):
    """Not solving a game is allowed; crashing, hanging or cheating is not."""
    for seed in SEEDS:
        result = play_game(_kind(name), create_state(level, seed), seed=seed, limits=LIMITS)
        assert result.result not in FAILURES, f"seed {seed}: {result.result}: {result.detail}"
```

`CUSTOM_NAMES` comes from `players/custom/players.yaml`, so a new bot is covered as
soon as its line is added. The same file checks that no name is repeated and that the
bot imports neither the solution nor another player. It runs in its own workflow, so
that a broken bot does not turn everybody else's pull requests red.

Equally valuable: tests that assert your library survives an implementation that
misbehaves. `tests/test_evaluation.py` defines deliberately broken bots: `Crashes`
raises an exception, `Illegal` cheats, `Hangs` never answers, `Circles` keeps moving
the same disc back and forth, `HangsAtBirth` hangs while being built. The tests assert
that each one loses its own game, with the reason recorded, and that the run
continues. That is
the difference between a runner that works and a runner you can leave unattended
with a stranger's code in it.

---

## Tests in continuous integration

Running tests locally is good; running them **automatically on every change** is
what makes them a real safety net. The
[`tests.yml` workflow](../github/actions.md#running-the-tests) runs `ruff`,
`mypy` and `pytest` on three Python versions for every push and pull request, so
a broken change is flagged on GitHub before anyone merges it.

The final step is to make that check **mandatory**: with
[branch protection](../github/repository-configuration.md#required-status-checks),
a pull request cannot be merged while its tests are red. Local `pytest`, CI and
branch protection then form a chain — you catch problems early, CI catches what
you missed, and the rules make sure nothing broken reaches `main`.

---

**Next:** [GitHub Actions](../github/actions.md) — the workflow that runs these tests.

**Also:** [Repository configuration](../github/repository-configuration.md) · [`tests/test_players.py`](https://github.com/jparisu/hanoi-arena/blob/main/tests/test_players.py)
