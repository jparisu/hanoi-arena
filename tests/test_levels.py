"""Levels and starting states."""

from __future__ import annotations

import pytest

from hanoiarena.game import is_solved
from hanoiarena.levels import LEVELS, Level, create_state
from hanoiarena.solver import can_solve


def test_the_three_levels():
    shape = [(lv.name, lv.pegs, lv.discs, lv.start) for lv in LEVELS]
    assert shape == [
        ("easy", 3, 4, "classic"), ("medium", 4, 6, "classic"), ("hard", 4, 7, "random"),
    ]


@pytest.mark.parametrize("level", LEVELS, ids=lambda lv: lv.name)
def test_every_level_is_playable_and_scorable(level):
    for seed in range(20):
        state = create_state(level, seed)
        assert (len(state.pegs), state.discs) == (level.pegs, level.discs)
        assert state.target == level.pegs - 1
        assert not is_solved(state) and can_solve(state)


def test_random_starts_are_repeatable_and_different():
    level = Level("x", pegs=4, discs=7, start="random")
    assert create_state(level, 3) == create_state(level, 3)
    assert len({create_state(level, seed).pegs for seed in range(20)}) > 15


def test_the_largest_disc_never_starts_in_place():
    level = Level("x", pegs=3, discs=2, start="random")
    assert all(2 not in create_state(level, seed).pegs[2] for seed in range(50))


@pytest.mark.parametrize("level", [
    Level("x", pegs=3, discs=0), Level("x", pegs=5, discs=3), Level("x", pegs=3, discs=3, start="?"),
    Level("x", pegs=3, discs=3, cost_mode="?"),
])
def test_unplayable_levels_are_rejected(level):
    with pytest.raises(ValueError):
        create_state(level)
