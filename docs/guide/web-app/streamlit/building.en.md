# Building the app

**Streamlit** turns a Python script into a web page. You call functions, it
renders widgets. There is no HTML to write, no JavaScript, no front-end build
step and no template language.

```console
$ pip install streamlit
$ streamlit run app.py
```

That opens a browser at `localhost:8501`. Save the file and the page reloads
itself — the edit-and-see loop is immediate, which is most of why Streamlit is
worth using.

!!! note "This repository does not ship a Streamlit app"
    Hanoi Arena's page is a [static site](../static-web/index.md). The code below
    is written against this project's public API so it stays concrete, but it
    is an illustration of the technique, not a file you will find in the
    repository.

---

## The one thing you must understand: the rerun

Streamlit has no component tree and no render function. Instead:

> **Every time the user interacts with anything, Streamlit runs your entire
> script again, from the first line to the last.**

```mermaid
flowchart LR
    A["user clicks a button"] --> B["the whole script<br/>runs again, top to bottom"]
    B --> C["the page is redrawn<br/>from what the script produced"]
    C --> A
```

Every confusing thing about Streamlit is a consequence of this, and every
Streamlit bug you will write is a rerun you did not expect. Two immediate
corollaries:

- **A plain local variable does not survive.** It is re-created from scratch on
  every interaction, so a game board kept in one resets on every click.
- **Expensive work is repeated.** Anything at the top of the script runs again
  on every click, including loading your player registry.

The fixes for those two are `st.session_state` and the cache decorators, below.
Learn those and Streamlit stops being surprising.

---

## Widgets

A widget call does two things at once: it draws the control, and it **returns
its current value** for this run.

```python
import streamlit as st
from hanoiarena.levels import LEVELS

levels    = {level.name: level for level in LEVELS}
level     = st.selectbox("Level", list(levels))            # "easy", "medium" or "hard"
seed      = st.number_input("Seed", min_value=0, value=0, step=1)
limit     = st.slider("Seconds per move", 10, 120, 60)
go        = st.button("New game")        # True only on the run the click caused
```

`st.button` is the odd one: it returns `True` on the single rerun triggered by
the click and `False` on every other. So `if go:` is not "the button is
pressed", it is "the button was *just* pressed" — which is exactly what you
want for starting a game, and exactly wrong for remembering that a game is in
progress.

The rest of the vocabulary is small:

| Call | Draws |
| --- | --- |
| `st.write`, `st.markdown` | text, with Markdown |
| `st.slider`, `st.number_input` | a number |
| `st.selectbox`, `st.radio` | one choice from a list |
| `st.checkbox`, `st.toggle` | a boolean |
| `st.button` | a button |
| `st.dataframe`, `st.table` | a table |
| `st.success`, `st.error`, `st.warning`, `st.info` | a coloured message |

---

## Layout

Four containers cover almost everything:

```python
left, right = st.columns(2)          # side by side
with left:
    st.write("The board")
with right:
    st.write("The move log")

with st.sidebar:                     # the panel on the left
    st.selectbox("Level", names)

tab_play, tab_rules = st.tabs(["Play", "Rules"])
with tab_play:
    st.write("…")

box = st.container()                 # a handle you can write into later
```

For a board, `st.columns` is the honest answer: one column per peg, with its discs
written on top and a button below. It is not beautiful, but it is a working, clickable
board in a few lines, and a working board beats a beautiful plan.

```python
state = st.session_state.state
for i, column in enumerate(st.columns(len(state.pegs))):
    discs = [str(disc) for disc in reversed(state.pegs[i])]
    column.text("\n".join(discs) or "(empty)")
    column.button(
        f"Peg {i + 1}", key=f"peg-{i}",
        on_click=pick, args=(i,), disabled=is_solved(state),
    )
```

`on_click` takes the function that must run **before** the rerun the click causes. So
when the script draws the board again, the move has already been made. With
`if column.button(...):` the board above would already have been drawn from the
previous state, and it would seem to be one click behind. `pick` is in the next
section.

!!! warning "Every widget needs a unique `key` in a loop"
    Streamlit identifies a widget by its position and arguments. Two buttons
    created in a loop with the same label collide, and you get
    `DuplicateWidgetID`. Pass an explicit `key=` built from the loop variables,
    as above.

---

## Keeping state between reruns

`st.session_state` is a dictionary that survives reruns, one per browser
session. It is where the game lives.

```python
import streamlit as st
from hanoiarena.game import apply_move, is_solved
from hanoiarena.levels import LEVELS, create_state

def new_game(level, seed):
    st.session_state.state = create_state(level, seed)
    st.session_state.source = None      # the peg picked, halfway through a move
    st.session_state.notice = ""

# Runs on every rerun, so guard the initialisation.
if "state" not in st.session_state:
    new_game(LEVELS[0], seed=0)

def pick(peg):
    """The first click picks where the disc leaves from; the second, where it goes."""
    source = st.session_state.source
    st.session_state.notice = ""
    if source is None:
        st.session_state.source = peg
        return
    st.session_state.source = None
    try:
        st.session_state.state = apply_move(st.session_state.state, (source, peg))
    except ValueError:
        st.session_state.notice = "That move is not legal."

if st.session_state.notice:
    st.error(st.session_state.notice)
```

A move in Hanoi is two clicks, and there is a rerun between one and the other. That is
why the source peg has to be in `st.session_state` too.

The `if "state" not in st.session_state` guard is the standard idiom. Without
it you reset the board on every click, which is the single most common
Streamlit bug there is.

!!! tip "Never trust a move you were handed"
    `apply_move` raises on an illegal move, and in the web app anyone can try one:
    putting a disc on a smaller one, picking an empty peg, double-clicking. Wrap the
    call and show a message, as above, instead of letting the page die with a stack
    trace. The engine stays strict; the app stays polite.

!!! tip "The time limit is checked on the click"
    Nothing runs between two clicks, so there is no clock ticking. Store
    `time.monotonic()` in `st.session_state` at the start of each move, the first one
    included, and compare in `pick` how much has passed **before** applying the move.

---

## Not repeating expensive work

Two decorators, and the difference between them matters:

```python
@st.cache_data                      # for values: results, dataframes, JSON
def load_leaderboard(path):
    return json.loads(Path(path).read_text())

@st.cache_resource                  # for objects: connections, registries, models
def load_registry():
    from hanoiarena.manifest import load_players
    return load_players("players/builtin/players.yaml")
```

`cache_data` returns a **copy** each time, so a caller cannot corrupt the cache.
`cache_resource` returns **the same object**, shared across sessions — right for
something expensive and read-only, wrong for anything holding per-game state.

If the app lets people watch a bot play, do not use the instance the registry holds. A
bot remembers its plan or the positions it has been through, and sharing it between two
visitors makes their games interfere. Build a fresh one per game with
`type(registry.get(name)).create(seed)` and put it in `st.session_state`.

---

## The app is a shell

This is the part that matters for the project, not just for Streamlit.

```mermaid
flowchart LR
    A["app.py<br/>widgets, layout, clicks"] -->|calls| B["your package<br/>rules, players"]
    B -->|new state| A
```

`app.py` may contain: widget calls, layout, and the translation from a click to
a move. It may **not** contain: the rules, the scoring formula, or a bot. Those live
in the package, which is also what the tests, the evaluation and everyone else's
bots import.

The test is simple — if you deleted `app.py`, could you still play a full game
from a Python prompt? If not, logic has leaked into the interface.

---

## Project layout

```text
your-project/
├── src/yourgame/           the library: rules, players, API
├── app.py                  the Streamlit app, at the repository root
├── requirements.txt        what the *deployment* installs
├── pyproject.toml          what the *library* needs
└── tests/
```

`app.py` at the root is a convention, and
[Streamlit Community Cloud](cloud.md) will look for it there.

`requirements.txt` is not the same list as your `pyproject.toml` dependencies.
It is what the host installs to run the app, so it needs Streamlit *and* your
own package:

```text
streamlit>=1.36
git+https://github.com/<you>/<your-project>@main
```

Installing your own package from Git — rather than copying the source next to
`app.py` — is what keeps the "one source of truth" promise true in deployment
as well as on your laptop. See
[Installation and usage](../../python-library/installation-and-usage.md).

---

**Next:** [Streamlit Community Cloud](cloud.md) — putting it online.

**Also:** [API](../../python-library/api.md) · [Static web](../static-web/index.md)
