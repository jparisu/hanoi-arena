"""Levels: how a starting state is generated.

A :class:`Level` fixes the size of the game and the kind of start.
:func:`create_state` turns it into a playable :class:`~hanoiarena.game.State`.
:data:`LEVELS` are the three difficulty levels, for people and for bots.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from .game import COST_SIZE, State, new_state

#: The whole tower starts on the first peg.
START_CLASSIC = "classic"
#: Every disc starts on a random peg.
START_RANDOM = "random"
#: Every value :attr:`Level.start` may take.
START_MODES = (START_CLASSIC, START_RANDOM)


@dataclass(frozen=True)
class Level:
    """The recipe for a starting state.

    Attributes:
        name: unique, human-readable name.
        pegs: number of pegs, 3 or 4.
        discs: number of discs, at least 1.
        start: ``"classic"`` or ``"random"``.
    """

    name: str
    pegs: int
    discs: int
    start: str = START_CLASSIC
    # Internal: every level uses the default.
    cost_mode: str = COST_SIZE


#: The three levels, in increasing order of difficulty.
LEVELS: tuple[Level, ...] = (
    Level("easy", pegs=3, discs=4),
    Level("medium", pegs=4, discs=6),
    Level("hard", pegs=4, discs=7, start=START_RANDOM),
)


def create_state(level: Level, seed: int = 0) -> State:
    """Return the starting state of ``level`` for ``seed``.

    The same level and seed always give the same state. In a random start the
    largest disc is never on the target peg already, so no game is trivial.

    Args:
        level: what to generate.
        seed: chooses the random start; a classic start ignores it.

    Raises:
        ValueError: if the level is not playable.
    """
    if level.start not in START_MODES:
        raise ValueError(f"start must be one of {START_MODES}, got {level.start!r}")
    if level.discs < 1:
        raise ValueError(f"at least one disc is needed, got {level.discs}")
    pegs: list[list[int]] = [[] for _ in range(level.pegs)]
    rng = random.Random(seed)
    target = level.pegs - 1
    for disc in range(level.discs, 0, -1):
        if level.start == START_CLASSIC:
            peg = 0
        else:
            peg = rng.randrange(target if disc == level.discs else level.pegs)
        pegs[peg].append(disc)
    return new_state(pegs, target=target, cost_mode=level.cost_mode)
