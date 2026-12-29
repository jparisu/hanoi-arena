"""Towers of Hanoi engine, for 3 or 4 pegs and any number of discs.

A tower of discs of different sizes must end, complete, on the target peg. Only
the top disc of a peg can move, and a disc never rests on a smaller one.

Design rules honored by this module:

* The **state** holds everything a player may need: where the discs are, which
  peg is the target, and how much has been spent so far. A bot receives this one
  object and nothing else.
* A :class:`State` is **immutable**. A bot can keep it, compare it or explore
  futures from it without any risk of corrupting the game.
* A **move** is a plain ``tuple[int, int]`` == ``(from_peg, to_peg)``.
* Every function is **pure**: :func:`apply_move` returns a brand-new state.

Time limits, failures and scores are not here. They live in
:mod:`hanoiarena.evaluation`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

#: The discs of every peg, each peg listed from bottom to top.
Pegs = tuple[tuple[int, ...], ...]
#: ``(from_peg, to_peg)``: move the top disc of one peg to another.
Move = tuple[int, int]

#: Numbers of pegs the game can be played with.
PEG_COUNTS = (3, 4)
#: Every move costs 1.
COST_UNIT = "unit"
#: A move costs the size of the disc that moves.
COST_SIZE = "size"
#: Every value :attr:`State.cost_mode` may take.
COST_MODES = (COST_UNIT, COST_SIZE)


@dataclass(frozen=True)
class State:
    """One moment of a game.

    Discs are numbered by size: ``1`` is the smallest. Pegs are numbered from
    ``0``.

    Two states with the same discs but a different :attr:`cost` or :attr:`moves`
    are **not** equal. A search must therefore remember visited :attr:`pegs`,
    never visited states.

    Attributes:
        pegs: the discs of each peg, from bottom to top. ``((3, 2, 1), (), ())``
            is a tower of three discs on the first peg.
        target: index of the peg where the full tower must end.
        cost: total cost paid so far. A move costs the size of the disc.
        moves: number of moves made so far.
    """

    pegs: Pegs
    target: int
    cost: int = 0
    moves: int = 0
    # Internal: every game of the project uses the default.
    cost_mode: str = COST_SIZE

    @property
    def discs(self) -> int:
        """Total number of discs in the game."""
        return sum(len(peg) for peg in self.pegs)

    def to_dict(self) -> dict[str, Any]:
        """Return the state as JSON-serializable data. See :func:`state_from_dict`."""
        return {
            "pegs": [list(peg) for peg in self.pegs],
            "target": self.target,
            "cost": self.cost,
            "moves": self.moves,
            "cost_mode": self.cost_mode,
        }


def _is_int(value: object) -> bool:
    """Return ``True`` for a real integer (``bool`` is an ``int`` in Python)."""
    return isinstance(value, int) and not isinstance(value, bool)


def new_state(
    pegs: Sequence[Sequence[int]],
    *,
    target: int | None = None,
    cost_mode: str = COST_SIZE,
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
    clean: Pegs = tuple(tuple(peg) for peg in pegs)
    if len(clean) not in PEG_COUNTS:
        raise ValueError(f"the game needs {PEG_COUNTS} pegs, got {len(clean)}")
    discs = [disc for peg in clean for disc in peg]
    if not all(_is_int(disc) for disc in discs):
        raise ValueError(f"discs must be integers, got {clean}")
    if not discs or sorted(discs) != list(range(1, len(discs) + 1)):
        raise ValueError(f"discs must be exactly 1..n, each one once, got {clean}")
    if any(list(peg) != sorted(peg, reverse=True) for peg in clean):
        raise ValueError(f"a disc cannot rest on a smaller one, got {clean}")
    if target is None:
        target = len(clean) - 1
    if not _is_int(target) or not 0 <= target < len(clean):
        raise ValueError(f"target must be a peg from 0 to {len(clean) - 1}, got {target!r}")
    if cost_mode not in COST_MODES:
        raise ValueError(f"cost_mode must be one of {COST_MODES}, got {cost_mode!r}")
    return State(pegs=clean, target=target, cost_mode=cost_mode)


def state_from_dict(data: Mapping[str, Any]) -> State:
    """Rebuild a state from :meth:`State.to_dict` data, validating it.

    Raises:
        ValueError: if the data does not describe a possible state.
    """
    try:
        state = new_state(
            data["pegs"],
            target=data["target"],
            cost_mode=data.get("cost_mode", COST_SIZE),
        )
        cost, moves = data.get("cost", 0), data.get("moves", 0)
    except (KeyError, TypeError) as exc:
        raise ValueError(f"not a valid state: {exc!r}") from exc
    if not _is_int(cost) or not _is_int(moves) or cost < 0 or moves < 0:
        raise ValueError(f"cost and moves must be non-negative integers, got {cost!r}, {moves!r}")
    return replace(state, cost=cost, moves=moves)


def is_legal(state: State, move: object) -> bool:
    """Return ``True`` if ``move`` can be played on ``state``.

    This is the single source of truth for "what is a legal move". ``move`` is
    typed ``object`` because its job is to judge what an *untrusted* player
    returned, which may be anything.
    """
    if not isinstance(move, (tuple, list)) or len(move) != 2:
        return False
    source, dest = move
    if not _is_int(source) or not _is_int(dest):
        return False
    count = len(state.pegs)
    if not 0 <= source < count or not 0 <= dest < count or source == dest:
        return False
    if not state.pegs[source]:
        return False
    return not state.pegs[dest] or state.pegs[source][-1] < state.pegs[dest][-1]


def legal_moves(state: State) -> list[Move]:
    """Return every legal ``(from_peg, to_peg)`` move, ordered by peg."""
    count = len(state.pegs)
    return [
        (source, dest)
        for source in range(count)
        for dest in range(count)
        if is_legal(state, (source, dest))
    ]


def move_cost(state: State, move: Move) -> int:
    """Return what ``move`` costs on ``state``.

    Raises:
        ValueError: if ``move`` is not legal.
    """
    if not is_legal(state, move):
        raise ValueError(f"illegal move {move!r} for pegs {state.pegs}")
    return state.pegs[move[0]][-1] if state.cost_mode == COST_SIZE else 1


def apply_move(state: State, move: Move) -> State:
    """Return a **new** state with ``move`` played and its cost added.

    Raises:
        ValueError: if ``move`` is not legal.
    """
    price = move_cost(state, move)
    source, dest = move
    pegs = list(state.pegs)
    disc = pegs[source][-1]
    pegs[source] = pegs[source][:-1]
    pegs[dest] = (*pegs[dest], disc)
    return replace(state, pegs=tuple(pegs), cost=state.cost + price, moves=state.moves + 1)


def is_solved(state: State) -> bool:
    """Return ``True`` if every disc is on the target peg."""
    return len(state.pegs[state.target]) == state.discs
