# Installation and usage

Once a library is packaged ([Organization](organization.md)), using it is a
`pip install` away. There are two paths, and you pick by what you are doing:

| I want to… | Install like this | When the code changes |
|---|---|---|
| 🧪 **use** the library (notebook, script) | [from GitHub](#install-from-github) | you reinstall |
| 🔧 **develop** the library | [local editable, `-e`](#install-locally) | the change is live at once |

---

## Install from GitHub

!!! warning
    When installing a library locally, it is worth using virtual environments, especially with libraries under development.
    This keeps our library from being installed system-wide, and keeps the dependencies of different libraries from mixing.
    Read [Install locally](#install-locally) for more information.

`pip` can install a package directly from a Git repository. This is the quickest
way to get `hanoiarena` into a notebook while the library is still moving:

```bash
pip install git+https://github.com/jparisu/hanoi-arena.git
```

This clones the repository behind the scenes, builds the package from its
`pyproject.toml`, and installs it — exactly as if it came from the Python Package
Index.

You can pin a specific **branch**, tag or commit by appending `@<ref>`:

```bash
pip install git+https://github.com/jparisu/hanoi-arena.git@main
```

!!! tip "Why install from GitHub?"
    While a library is under active development and not yet published to PyPI,
    installing from GitHub means everyone always gets the latest code from a
    chosen branch, with a single command and no manual steps. It is the natural
    fit for a notebook-based workflow.

---

## Use it in a notebook

In a Colab notebook, install in a cell (the leading `!` runs a shell command),
then import and use the library:

```python
!pip install git+https://github.com/jparisu/hanoi-arena.git
```

```python
from hanoiarena.game import apply_move, legal_moves
from hanoiarena.levels import LEVELS, create_state

state = create_state(LEVELS[0])          # the easy level: 3 pegs and 4 discs
print(state.pegs)                        # ((4, 3, 2, 1), (), ())
print(legal_moves(state))                # [(0, 1), (0, 2)]

state = apply_move(state, (0, 2))
print(state.pegs, state.cost)            # ((4, 3, 2), (), (1,)) 1
```

That installs the **engine**: the rules, the levels and the evaluation. The players
are not inside the package, because they live in the `players/` folder of the
repository ([Organization](organization.md)). To use them you also need a clone, and
to tell `load_players` where the list is:

```python
!git clone https://github.com/jparisu/hanoi-arena.git
```

```python
from hanoiarena.evaluation import play_game
from hanoiarena.manifest import load_players

registry = load_players("hanoi-arena/players/builtin/players.yaml")
print(registry.names())                  # ['random', 'greedy', 'recursive']

result = play_game(type(registry.get("greedy")), create_state(LEVELS[0]))
print(result.result, result.cost, result.optimal)   # solved 23 15
```

With no arguments, `load_players()` looks for the players next to the source code.
That works in an [editable install](#install-locally), and fails with
`Manifest not found` if you have only installed the package.

!!! note "Restart the runtime after installing"
    If you had already imported `hanoiarena` in a notebook and then install a
    new version, restart the runtime (**Runtime → Restart**) so the new code is
    picked up. Python caches imported modules for the life of the session.

---

## Install locally

For developing the library itself — rather than just using it — install it
**locally** in a virtual environment. A virtual environment is an isolated Python
installation for one project, so its dependencies do not clash with anything
else on your machine:

```bash
python -m venv .venv          # create the environment
source .venv/bin/activate     # activate it (Windows: .venv\Scripts\activate)
pip install -e ".[dev]"       # editable install, with the dev extra
```

Two flags make this a *development* install:

- **`-e` (editable).** The package is installed as a link to your source, so your
  edits take effect immediately — no reinstalling after every change.
- **`.[dev]`** installs the package *plus* its `dev` extra (`pytest`, `ruff`,
  `mypy`), so you can run the suite right away (see [Testing](testing.md)). Use
  `.[docs]` to work on the documentation instead.

This is exactly what the [`tests.yml` workflow](../github/actions.md#running-the-tests)
does in CI, so a green local run means a green run on GitHub.

The install also puts the project's console script on your `PATH`, courtesy of
`[project.scripts]` in `pyproject.toml`:

```bash
hanoi-evaluate --games 1
```

It evaluates every player of the clone and writes the result to
`results/leaderboard.json`, a folder Git ignores.

---

**Next:** [API](api.md) — what a clean public interface for the library should look like.

**Also:** [Testing](testing.md)
