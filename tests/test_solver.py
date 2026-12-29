"""The exact solution."""

from __future__ import annotations

import pytest

from hanoiarena import solver
from hanoiarena.game import apply_move, is_solved, new_state
from hanoiarena.levels import Level, create_state


@pytest.mark.parametrize("by_size", [False, True])
@pytest.mark.parametrize("discs", range(1, 8))
def test_the_three_peg_formula_matches_a_full_search(discs, by_size):
    """The formula and the search are independent, so agreeing everywhere proves both."""
    for position, cost in solver._distances(3, discs, 2, by_size).items():
        assert solver._three_peg_cost(position, 2, by_size) == cost


@pytest.mark.parametrize(("pegs", "discs", "cost_mode", "expected"), [
    (3, 4, "unit", 15), (3, 10, "unit", 1023), (3, 4, "size", 26),
    (4, 4, "unit", 9), (4, 6, "unit", 17), (4, 7, "unit", 25), (4, 8, "unit", 33),
])
def test_known_classic_solutions(pegs, discs, cost_mode, expected):
    state = create_state(Level("x", pegs=pegs, discs=discs, cost_mode=cost_mode))
    assert solver.optimal_cost(state) == expected


@pytest.mark.parametrize("cost_mode", ["unit", "size"])
@pytest.mark.parametrize("pegs", [3, 4])
def test_following_the_optimal_moves_pays_the_optimal_cost(pegs, cost_mode):
    level = Level("x", pegs=pegs, discs=6, start="random", cost_mode=cost_mode)
    for seed in range(5):
        state = create_state(level, seed)
        expected = solver.optimal_cost(state)
        while not is_solved(state):
            state = apply_move(state, solver.optimal_move(state))
        assert state.cost == expected


def test_any_target_peg():
    assert solver.optimal_cost(new_state([[2, 1], [], []], target=1)) == 4
    assert solver.optimal_cost(new_state([[], [], [], [2, 1]], target=0)) == 4


def test_three_pegs_have_no_size_limit():
    state = create_state(Level("x", pegs=3, discs=64, cost_mode="unit"))
    assert solver.optimal_cost(state) == 2**64 - 1


def test_too_many_discs_with_four_pegs():
    state = create_state(Level("x", pegs=4, discs=solver.MAX_SEARCH_DISCS + 1))
    assert not solver.can_solve(state)
    with pytest.raises(ValueError, match="limited"):
        solver.optimal_cost(state)


def test_no_optimal_move_once_solved():
    with pytest.raises(ValueError):
        solver.optimal_move(new_state([[], [], [1]]))
