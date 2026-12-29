"""Tests for the browser bridge, ``web/webglue.py``.

It is shipped code: the page calls it for every rule, score and bot move. How it
handles a bad bot matters most, because a page must never be taken down by one.
"""

from __future__ import annotations

import json
import time

import pytest
import webglue
from players.builtin.recursive import Recursive

from hanoiarena.evaluation import (
    BUILD_ERROR,
    BUILD_TIMEOUT,
    ERROR,
    ILLEGAL_MOVE,
    MOVE_TIMEOUT,
    SOLVED,
    TOTAL_TIMEOUT,
    Limits,
    play_game,
)
from hanoiarena.levels import LEVELS, create_state
from hanoiarena.player import Player
from hanoiarena.solver import optimal_cost

EASY = {"pegs": 3, "discs": 4, "start": "classic", "seed": 0, "player": ""}


def ok(answer: str):
    """Return the value of a successful answer."""
    data = json.loads(answer)
    assert "error" not in data, data
    return data["ok"]


def error(answer: str) -> str:
    """Return the message of a refused call."""
    return json.loads(answer)["error"]


def new_game(**changes):
    return ok(webglue.new_game(json.dumps({**EASY, **changes})))


@pytest.fixture(autouse=True)
def loaded():
    webglue.init(".")


@pytest.fixture
def admit():
    """Return a function that makes a player available in the page."""

    def register(cls: type[Player]) -> None:
        webglue._require_registry().register(object.__new__(cls))

    return register


# --------------------------------------------------------------------------- #
# What can be played                                                          #
# --------------------------------------------------------------------------- #

def test_players_carry_their_identity():
    entries = ok(webglue.players())
    assert {"random", "greedy", "recursive"} <= {e["name"] for e in entries}
    for entry in entries:
        assert entry["icon"].strip() and entry["authors"] and entry["description"].strip()


def test_setup_comes_from_the_engine():
    setup = ok(webglue.setup())
    assert [level["name"] for level in setup["levels"]] == [level.name for level in LEVELS]
    assert set(setup["max_discs"]) == {"3", "4"}


@pytest.mark.parametrize("pegs", webglue.MAX_DISCS)
def test_the_largest_game_of_the_page_can_be_scored(pegs):
    view = new_game(pegs=pegs, discs=webglue.MAX_DISCS[pegs], start="random")
    state = json.dumps(view["state"])
    assert ok(webglue.grade(state, state))["optimal"] > 0


@pytest.mark.parametrize(
    "bad",
    [
        {"pegs": 5}, {"pegs": None}, {"pegs": True}, {"pegs": "3"}, {"pegs": [3]},
        {"discs": 0}, {"discs": 11}, {"discs": 2.5}, {"pegs": 4, "discs": 9},
        {"start": "easy"}, {"start": None}, {"start": "position"},
        {"seed": None}, {"seed": 1.5}, {"player": "nobody"}, {"player": ["random"]},
    ],
)
def test_impossible_games_are_refused(bad):
    assert error(webglue.new_game(json.dumps({**EASY, **bad})))


# --------------------------------------------------------------------------- #
# Playing                                                                     #
# --------------------------------------------------------------------------- #

def test_the_same_seed_gives_the_state_of_the_evaluation():
    for level in LEVELS:
        config = {"pegs": level.pegs, "discs": level.discs, "start": level.start, "seed": 7}
        assert new_game(**config)["state"] == create_state(level, 7).to_dict()


def test_a_person_can_choose_the_position():
    view = new_game(start="position", position=[2, 0, 0, 1])
    assert view["state"]["pegs"] == [[3, 2], [4], [1]] and view["result"] is None


@pytest.mark.parametrize(
    "position",
    [None, "0000", [], [0, 0, 0], [0, 0, 0, 3], [0, 0, 0, -1], [0, 0, 0, None], [0, 0, 0, True],
     [2, 2, 2, 2]],
)
def test_impossible_positions_are_refused(position):
    assert error(webglue.new_game(json.dumps({**EASY, "start": "position", "position": position})))


def test_play_returns_everything_the_page_shows():
    view = new_game(discs=2)
    assert view["legal"] == [[0, 1], [0, 2]] and view["result"] is None
    for move in ([0, 1], [0, 2], [1, 2]):
        view = ok(webglue.play(json.dumps(view["state"]), json.dumps(move)))
    assert view["state"]["pegs"] == [[], [], [2, 1]] and view["state"]["cost"] == 4
    assert view["result"] == SOLVED and view["legal"] == []


@pytest.mark.parametrize("move", ["[1, 0]", "[0, 0]", "[0, 9]", "[0]", "null", "[true, false]", "nonsense"])
def test_illegal_moves_are_errors(move):
    assert error(webglue.play(json.dumps(new_game()["state"]), move))


def test_hints_lead_to_a_perfect_score():
    view = start = new_game(pegs=4, discs=5, start="random", seed=3)
    while view["result"] is None:
        state = json.dumps(view["state"])
        view = ok(webglue.play(state, json.dumps(ok(webglue.hint(state)))))
    grade = ok(webglue.grade(json.dumps(start["state"]), json.dumps(view["state"])))
    assert grade == {"optimal": view["state"]["cost"], "score": 100.0}


def test_an_unsolved_game_scores_zero():
    state = json.dumps(new_game()["state"])
    assert ok(webglue.grade(state, state)) == {"optimal": 26, "score": 0.0}


# --------------------------------------------------------------------------- #
# Shared replays                                                              #
# --------------------------------------------------------------------------- #

def test_replay_returns_every_state():
    shared = ok(webglue.replay(json.dumps({**EASY, "discs": 2}), "010212"))
    assert shared["moves"] == [[0, 1], [0, 2], [1, 2]]
    assert len(shared["states"]) == 4 and shared["view"]["state"] == shared["states"][-1]
    assert shared["view"]["result"] == SOLVED


@pytest.mark.parametrize(
    "moves",
    ["0", "0x", "09", "<b>", "01 02", "01\n", "٠١", "0101", "01021202", "01" * 20_000],
)
def test_replay_refuses_what_could_not_be_played(moves):
    assert error(webglue.replay(json.dumps({**EASY, "discs": 2}), moves))


# --------------------------------------------------------------------------- #
# Bots                                                                        #
# --------------------------------------------------------------------------- #

def bot_game(name: str, **config):
    """Play a whole game as the page does; return the last answer and every move."""
    view = new_game(player=name, **config)
    started = ok(webglue.start_bot(name, config.get("seed", 0)))
    if started["failure"]:
        return started, []
    moves: list[tuple[int, ...]] = []
    while True:
        answer = ok(webglue.bot_move(json.dumps(view["state"])))
        if answer["failure"]:
            return answer, moves
        moves.append(tuple(answer["move"]))
        view = answer["view"]
        if view["result"]:
            return answer, moves


@pytest.mark.parametrize("name", ["random", "greedy", "recursive"])
def test_a_bot_plays_as_in_the_evaluation(name):
    level = LEVELS[0]
    answer, moves = bot_game(name, seed=5)
    cls = type(webglue._require_registry().get(name))
    official = play_game(cls, create_state(level, 5), seed=5, use_subprocess=False)
    assert len(moves) == official.moves
    assert answer["view"]["state"]["cost"] == official.cost
    assert answer["view"]["result"] == official.result == SOLVED
    assert answer["elapsed_ms"] >= 0


def test_the_recursive_bot_is_perfect_with_three_pegs():
    answer, _ = bot_game("recursive", discs=6, start="random", seed=2)
    start = create_state(webglue.Level("x", 3, 6, start="random"), 2)
    assert answer["view"]["state"]["cost"] == optimal_cost(start)


def test_every_game_has_a_new_instance():
    ok(webglue.start_bot("greedy", 0))
    first = webglue._BOT
    ok(webglue.start_bot("greedy", 0))
    assert first is not None and webglue._BOT is not None
    assert webglue._BOT.player is not first.player
    assert webglue._BOT.player is not webglue._require_registry().get("greedy")


def test_an_unknown_bot_is_refused():
    assert error(webglue.start_bot("nobody", 0))


class Stub(Recursive):
    """A bot under test. Each test changes one thing."""

    @classmethod
    def get_name(cls):
        return "stub"


def test_a_crash_ends_the_game(admit):
    class Crash(Stub):
        def choose_move(self, state):
            raise SystemExit("kaboom")

    admit(Crash)
    answer, _ = bot_game("stub")
    assert answer["failure"]["result"] == ERROR and "kaboom" in answer["failure"]["detail"]


@pytest.mark.parametrize("move", [(0, 9), None, "01", (0, 0), (True, False), [[0], [1]]])
def test_an_illegal_move_ends_the_game(admit, move):
    class Cheat(Stub):
        def choose_move(self, state):
            return move

    admit(Cheat)
    answer, _ = bot_game("stub")
    assert answer["failure"]["result"] == ILLEGAL_MOVE and answer["view"] is None


def test_a_bot_that_cannot_be_built(admit):
    class NoStart(Stub):
        def __init__(self):
            raise ValueError("no engine")

    admit(NoStart)
    answer, _ = bot_game("stub")
    assert answer["failure"]["result"] == BUILD_ERROR and "no engine" in answer["failure"]["detail"]


@pytest.mark.parametrize(
    ("limits", "result"),
    [
        (Limits(build_ms=5), BUILD_TIMEOUT),
        (Limits(move_ms=5), MOVE_TIMEOUT),
        (Limits(total_ms=50), TOTAL_TIMEOUT),
    ],
)
def test_time_limits(admit, monkeypatch, limits, result):
    class Slow(Stub):
        def __init__(self):
            time.sleep(0.02)

        def choose_move(self, state):
            time.sleep(0.02)
            return super().choose_move(state)

    admit(Slow)
    monkeypatch.setattr(webglue, "LIMITS", limits)
    answer, _ = bot_game("stub")
    assert answer["failure"]["result"] == result
