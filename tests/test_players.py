"""The player API and the reference players."""

from __future__ import annotations

import pytest
from players.builtin.greedy import Greedy
from players.builtin.random import Random
from players.builtin.recursive import Recursive

from hanoiarena.evaluation import SOLVED, play_game
from hanoiarena.levels import LEVELS, Level, create_state
from hanoiarena.manifest import BUILTIN, BUILTIN_MANIFEST, load_players
from hanoiarena.player import Player
from hanoiarena.registry import Registry


def test_a_player_must_declare_everything():
    class Nameless(Player):
        def choose_move(self, state):
            return (0, 1)

    with pytest.raises(TypeError, match="get_name"):
        Nameless.create(seed=0)


def test_the_builtin_manifest_admits_the_three_reference_players():
    registry = load_players({BUILTIN: BUILTIN_MANIFEST}, registry=Registry(), strict=True)
    assert registry.names() == ["random", "greedy", "recursive"]
    assert len({player.get_icon() for player in registry.all()}) == 3


@pytest.mark.parametrize("cls", [Random, Greedy, Recursive])
@pytest.mark.parametrize("level", LEVELS, ids=lambda lv: lv.name)
def test_reference_players_solve_every_level(cls, level):
    result = play_game(cls, create_state(level, 1), seed=1, use_subprocess=False)
    assert result.result == SOLVED, result.detail


def test_random_depends_only_on_its_seed():
    start = create_state(LEVELS[0])

    def moves(seed):
        return play_game(Random, start, seed=seed, use_subprocess=False).moves

    assert moves(1) == moves(1) != moves(2)


def test_greedy_is_good_only_in_the_easy_level():
    scores = [play_game(Greedy, create_state(lv), use_subprocess=False).score for lv in LEVELS]
    assert scores[0] > 50 > 5 > max(scores[1:])


@pytest.mark.parametrize("discs", [1, 4, 8])
def test_recursive_is_perfect_with_three_pegs(discs):
    level = Level("x", pegs=3, discs=discs, start="random")
    for seed in range(10):
        assert play_game(Recursive, create_state(level, seed), use_subprocess=False).score == 100


def test_recursive_solves_four_pegs_but_not_well():
    results = [
        play_game(Recursive, create_state(LEVELS[2], seed), use_subprocess=False)
        for seed in range(10)
    ]
    assert all(r.result == SOLVED for r in results)
    assert sum(r.score for r in results) / 10 < 60
