"""The exact solution, used as a yardstick to score games and to give hints.

**A submitted bot may not import this module.** The Custom players workflow
checks it. Finding good moves is the exercise.

With 3 pegs there is a direct formula, valid for any number of discs. With 4 pegs
there is none that covers every position, so :func:`optimal_cost` explores all the
positions backwards from the solution (Dijkstra's algorithm) and keeps the result.
That is why it accepts at most :data:`MAX_SEARCH_DISCS` discs.
"""

from __future__ import annotations

import heapq
from functools import lru_cache

from .game import COST_SIZE, Move, State, apply_move, is_solved, legal_moves, move_cost

#: Most discs solved exactly with 4 pegs. Each extra disc multiplies time and
#: memory by four.
MAX_SEARCH_DISCS = 8

#: Which peg holds each disc, smallest disc first.
_Position = tuple[int, ...]


def can_solve(state: State) -> bool:
    """Return ``True`` if the exact solution of ``state`` is affordable."""
    return len(state.pegs) == 3 or state.discs <= MAX_SEARCH_DISCS


def optimal_cost(state: State) -> int:
    """Return the least cost needed to solve the game **from** ``state``.

    What was already paid (:attr:`State.cost`) is not included.

    Raises:
        ValueError: if the game is too large; see :func:`can_solve`.
    """
    if not can_solve(state):
        raise ValueError(
            f"the exact solution with {len(state.pegs)} pegs is limited to "
            f"{MAX_SEARCH_DISCS} discs, got {state.discs}"
        )
    by_size = state.cost_mode == COST_SIZE
    position = _position(state)
    if len(state.pegs) == 3:
        return _three_peg_cost(position, state.target, by_size)
    return _distances(len(state.pegs), state.discs, state.target, by_size)[position]


def optimal_move(state: State) -> Move:
    """Return a move that starts a cheapest solution.

    Raises:
        ValueError: if the game is already solved or too large.
    """
    if is_solved(state):
        raise ValueError("the game is already solved")
    return min(
        legal_moves(state),
        key=lambda move: move_cost(state, move) + optimal_cost(apply_move(state, move)),
    )


def _position(state: State) -> _Position:
    """Return the peg of each disc, smallest first."""
    where = {disc: index for index, peg in enumerate(state.pegs) for disc in peg}
    return tuple(where[disc] for disc in range(1, state.discs + 1))


def _three_peg_cost(position: _Position, target: int, by_size: bool) -> int:
    """Return the least cost with 3 pegs, looking at discs from largest to smallest.

    A disc already in place costs nothing. Otherwise the smaller ones must gather
    on the spare peg, the disc moves once, and the smaller tower moves on top.
    """
    towers = [0]  # towers[k]: cost of moving a full tower of k discs
    for size in range(1, len(position) + 1):
        towers.append(2 * towers[-1] + (size if by_size else 1))
    total = 0
    for size in range(len(position), 0, -1):
        peg = position[size - 1]
        if peg != target:
            total += (size if by_size else 1) + towers[size - 1]
            target = 3 - peg - target
    return total


@lru_cache(maxsize=8)
def _distances(pegs: int, discs: int, target: int, by_size: bool) -> dict[_Position, int]:
    """Return the least cost from every position to the solution.

    Moves can be undone at the same price, so searching backwards from the
    solution is the same as searching forwards.
    """
    solved: _Position = (target,) * discs
    best = {solved: 0}
    queue = [(0, solved)]
    while queue:
        cost, position = heapq.heappop(queue)
        if cost > best[position]:
            continue
        tops: dict[int, int] = {}
        for index, peg in enumerate(position):
            tops.setdefault(peg, index)
        for peg, index in tops.items():
            step = cost + (index + 1 if by_size else 1)
            for dest in range(pegs):
                if dest == peg or tops.get(dest, discs) < index:
                    continue
                reached = (*position[:index], dest, *position[index + 1 :])
                if step < best.get(reached, step + 1):
                    best[reached] = step
                    heapq.heappush(queue, (step, reached))
    return best
