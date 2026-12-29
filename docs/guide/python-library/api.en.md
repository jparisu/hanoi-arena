# API

The **API** (Application Programming Interface) of a library is its *public
face*: the objects, functions and methods that users are meant to touch.
Everything else is an implementation detail you are free to change. Designing
that *face* well is what separates a library people enjoy using from one they
fight with.

!!! tip "The part that already exists"
    Everything below is illustrated by real, shipped code. The
    [Player API](../../game/upload-a-bot/player-api.md) page is the current public
    contract of `hanoiarena`. Read this page for *why* an API looks the way it does,
    and that one for *what* the library offers today.

---

## What an API is here

Think of a library as having two sides:

```mermaid
flowchart LR
    U["👤 The user"] --> API["🚪 Public API<br/>Player · game · Registry"]
    API --> INT["🔧 Internals<br/>manifest · solver · evaluation"]

    style API stroke-width:3px
```

| | Public API | Internals |
|---|---|---|
| Who touches it | anyone importing your package | only you |
| Can you change it | not without breaking someone | whenever you like |
| How it is marked | listed in `__all__`, documented | a leading `_underscore` |

The value of the distinction is freedom: as long as the public API keeps its
shape, you can refactor everything behind it without breaking a single user. The
first job of API design is therefore to **decide what is public** and to make
that boundary obvious.

In Python, the boundary is drawn by convention and by `__all__`:

- Names prefixed with an underscore (`_helper`, `_Cache`) are **private** — a
  signal that users should not rely on them.
- The `__all__` list in a module names its **public** objects. It documents the
  intended surface and controls what `from hanoiarena import *` brings in.

This is how `hanoiarena` does it, with its public API stated explicitly in
`__init__.py`:

```python
# src/hanoiarena/__init__.py
from . import game, levels
from .game import Move, State
from .player import Player
from .registry import REGISTRY, Registry

__all__ = ["game", "levels", "Move", "State", "Player", "Registry", "REGISTRY", "__version__"]
__version__ = "0.1.0"
```

Eight names. A user writes `from hanoiarena import Player` and never has to know
which module it lives in — nor that the evaluation, right next door, starts one
process per game and watches it through shared memory, details they are promised
nothing about.

---

## Designing a good one

Five principles make an interface predictable and pleasant:

| Principle | What it means in practice |
|---|---|
| **Consistency** | similar things look similar. In `hanoiarena.game`, the functions that query or advance a game all take the state as their first argument and none of them modifies it: once you have called one, you can predict the rest |
| **Small signatures** | few parameters, sensible defaults, no surprises |
| **Meaningful names** | `legal_moves`, `is_solved`, `move_cost` say what they are. Avoid abbreviations only the author understands |
| **Type hints** | they document the interface, enable autocompletion and catch mistakes before runtime. Add `py.typed` so users get the benefit too |
| **Docstrings** | every public object says what it does, what it takes and what it returns |

```python
def new_state(
    pegs: Sequence[Sequence[int]],
    *,
    target: int | None = None,
) -> State:
    """Build a validated starting state.

    Args:
        pegs: the discs of each peg, from bottom to top.
        target: peg where the tower must end; the last one by default.

    Returns:
        A state with nothing spent yet.

    Raises:
        ValueError: if the number of pegs is not supported, the discs are not
            exactly ``1..n``, a disc rests on a smaller one, or any other value
            is out of range.
    """
```

The type hints and the docstring together tell a user everything they need in
order to call `new_state` correctly, without reading its body.

---

## Designing a plug-in API

Some libraries are called *by* users. Others are **implemented by** them: the
library defines a shape, and users supply the code that fills it. A game arena is
the second kind — an outsider writes a class, the library runs it.

```mermaid
flowchart LR
    subgraph N["Normal library"]
        direction LR
        U1["👤 You"] -->|"you call"| L1["📦 Library"]
    end
    subgraph P["Plug-in library"]
        direction LR
        L2["📦 Library"] -->|"calls you"| U2["👤 Your class"]
    end
```

That inverts the design problem, and three decisions carry most of the weight:

| Decision | Because the caller needs… |
|---|---|
| **abstract base class** | Python to reject an incomplete implementation, at the point of failure |
| **identity on classmethods** | to label a player **without constructing one** |
| **`create(seed)` factory** | a single construction path, the same for everyone |

### An abstract base class is a contract Python enforces

```python
from abc import ABC, abstractmethod

class Player(ABC):
    @classmethod
    @abstractmethod
    def get_name(cls) -> str: ...

    @abstractmethod
    def choose_move(self, state: State) -> Move: ...
```

Subclassing `ABC` and marking methods `@abstractmethod` means Python itself
refuses to build an incomplete implementation:

```text
TypeError: Can't instantiate abstract class MyBot without an
           implementation for abstract method 'get_name'
```

That error arrives at the moment of the mistake, with the name of the missing
method in it. A `NotImplementedError` raised from a base method would arrive
later, from somewhere else, during an evaluation.

### Keep the contract as small as the job allows

`Player` asks for four identity accessors and **one** playing method. There is
deliberately no `on_game_start`, no move history, no timer, and no argument for the
level or the cost. Everything a bot may need to know about the game — the discs, the
goal, what a move costs, what has been spent and the moves left — travels in one
single object, the state. So the day the game has one more piece of data, a field is
added and no bot stops working.

Every parameter in an interface is one more thing an outsider can misunderstand,
and one more thing you can never remove. Concerns that belong to the *caller* —
the time limit, which games are played, how they are scored — stay in the caller.
What is part of the contract, and worth writing down, is how long the object lives:
here the same instance plays the whole game, so a bot can plan once and remember its
plan.

### Put identity on classmethods, and construction behind a factory

```python
@classmethod
def get_name(cls) -> str: ...

@classmethod
def create(cls, seed: int) -> Player:
    return cls()
```

Both choices exist because of what the *caller* needs:

- **Classmethod identity** lets the evaluation, the documentation and the web
  page label a player **without constructing one**. Building an object just to
  ask its name is a surprising cost and a surprising failure mode.
- **A `create(seed)` factory** gives the caller one uniform construction path.
  The alternative — a `seed` parameter on every `__init__` — puts an evaluation
  concern in the signature every author has to write, and forces the caller to
  inspect signatures to find out which classes accept what. The default
  implementation ignores the seed, so a deterministic bot writes nothing.

### Discovery: an explicit list beats a folder scan

`hanoiarena` finds players through hand-edited lists. There are two, one for the
reference players (`players/builtin/players.yaml`) and one for those that arrive by
pull request (`players/custom/players.yaml`). That way a new bot never touches the
first one:

```yaml
players:
  - file: random.py
    class: Random

  - file: greedy.py
    class: Greedy
```

Scanning `players/*.py` would have been less typing. It would also mean **running
a stranger's top-level code merely to discover it**, and it would hide what is
being admitted. With a manifest, a reviewer sees the new file and the single line
that admits it in one diff — the trust boundary is the review, and the review is
visible.

Note also what the manifest does *not* contain: the player's name, authors and
description. Those come from the class, because duplicating them here would give
two sources of truth and one of them would drift.

The **name is unique**, ignoring case, among the players of both lists. The registry
refuses to store a repeated name, and the check of the submitted bots loads both lists
in strict mode, so a duplicate turns the pull request red instead of disappearing with
a warning.

!!! tip "The general rule"
    When a design choice is not obvious, write down *why* in the module
    docstring. `hanoiarena/player.py` opens with some thirty lines explaining the
    decisions above. The next person to touch it — very possibly you —
    will not have to re-derive them.

---

## Documenting the API automatically

An API reference written by hand goes stale quickly: someone renames a parameter
and the page still shows the old one. The fix is to generate the page **from the
docstrings**, so there is only ever one copy of the truth.

[mkdocstrings](https://mkdocstrings.github.io/) does that for MkDocs. A directive
in a page:

```markdown
::: hanoiarena.game
```

renders the signature, the type hints, the argument table and the source code of
every object. That is how the [API reference](../../game/advanced/api.md) of this
project is built.

Two habits make the generated page worth reading:

- **Write docstrings in a consistent style.** This project uses the Google style
  shown above (`Args:`, `Returns:`, `Raises:`), declared once in `mkdocs.yml`.
- **Document the *why*, not the signature.** The signature is already on the
  page. What the reader cannot see is why the parameter exists.

---

**Next:** [Player API](../../game/upload-a-bot/player-api.md) — the same ideas, applied: the real public contract of `hanoiarena`.

**Also:** [Testing](testing.md) · [MkDocs](../documentation/mkdocs.md)
