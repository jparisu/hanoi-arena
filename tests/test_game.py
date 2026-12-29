"""Rules of the game."""

from __future__ import annotations

import dataclasses
import json

import pytest

from hanoiarena import game
from hanoiarena.game import COST_UNIT, apply_move, is_legal, legal_moves, new_state, state_from_dict


def test_new_state_defaults():
    state = new_state([[3, 2, 1], [], []])
    assert state.pegs == ((3, 2, 1), (), ())
    assert (state.target, state.discs, state.cost, state.moves) == (2, 3, 0, 0)


@pytest.mark.parametrize("pegs", [
    [[1], []],                      # too few pegs
    [[1], [], [], [], []],          # too many pegs
    [[], [], []],                   # no discs
    [[1, 2], [], []],               # large on small
    [[3, 1], [], []],               # a disc is missing
    [[2, 1], [1], []],              # a disc is repeated
    [[2, True], [], []],            # not an integer
    [["1"], [], []],
])
def test_impossible_boards_are_rejected(pegs):
    with pytest.raises(ValueError):
        new_state(pegs)


@pytest.mark.parametrize("options", [
    {"target": 3}, {"target": -1}, {"target": True}, {"cost_mode": "free"},
])
def test_bad_options_are_rejected(options):
    with pytest.raises(ValueError):
        new_state([[1], [], []], **options)


def test_legal_moves():
    assert legal_moves(new_state([[3, 2, 1], [], []])) == [(0, 1), (0, 2)]
    assert legal_moves(new_state([[3], [2], [1]])) == [(1, 0), (2, 0), (2, 1)]
    assert len(legal_moves(new_state([[4], [3], [2], [1]]))) == 6


@pytest.mark.parametrize("move", [
    (1, 0), (0, 0), (0, 3), (-1, 1), (0, -1), (0,), (0, 1, 2), None, "01", 5, (0.0, 1),
    (False, True), {0, 1}, iter((0, 1)),
])
def test_anything_that_is_not_a_legal_move_is_rejected(move):
    state = new_state([[2, 1], [], []])
    assert not is_legal(state, move)
    with pytest.raises(ValueError):
        apply_move(state, move)


def test_a_disc_cannot_rest_on_a_smaller_one():
    state = new_state([[2], [1], []])
    assert not is_legal(state, (0, 1))
    assert is_legal(state, (1, 0))


def test_apply_move_returns_a_new_state_and_adds_the_cost():
    start = new_state([[3], [2], [1]])
    after = apply_move(start, (1, 0))
    assert start.pegs == ((3,), (2,), (1,)) and start.cost == 0
    assert after.pegs == ((3, 2), (), (1,))
    assert (after.cost, after.moves) == (2, 1)
    assert apply_move(new_state([[3], [2], [1]], cost_mode=COST_UNIT), (1, 0)).cost == 1


def test_a_state_cannot_be_modified():
    state = new_state([[1], [], []])
    with pytest.raises(dataclasses.FrozenInstanceError):
        state.cost = 5  # type: ignore[misc]


def test_solved_only_on_the_target_peg():
    assert game.is_solved(new_state([[], [], [2, 1]]))
    assert not game.is_solved(new_state([[], [2, 1], []]))
    assert game.is_solved(new_state([[], [2, 1], []], target=1))


def test_json_round_trip():
    state = apply_move(new_state([[2, 1], [], [], []], cost_mode=COST_UNIT), (0, 1))
    assert state_from_dict(json.loads(json.dumps(state.to_dict()))) == state


@pytest.mark.parametrize("data", [
    {}, {"pegs": 3, "target": 0}, {"pegs": [[1], [], []]},
    {"pegs": [[1], [], []], "target": 2, "cost": -1},
    {"pegs": [[1], [], []], "target": 2, "moves": "2"},
])
def test_bad_json_is_rejected(data):
    with pytest.raises(ValueError):
        state_from_dict(data)
