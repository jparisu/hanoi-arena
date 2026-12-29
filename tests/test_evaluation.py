"""The evaluation runner: limits, failures, scores and the results file."""

from __future__ import annotations

import json
import os
import statistics
import threading
import time
from datetime import datetime, timezone

import pytest
from players.builtin.random import Random
from players.builtin.recursive import Recursive

from hanoiarena import evaluation as ev
from hanoiarena.evaluation import Limits, play_game, run_evaluation
from hanoiarena.game import new_state
from hanoiarena.levels import LEVELS, Level, create_state
from hanoiarena.registry import Registry

START = new_state([[2, 1], [], []])
#: Short limits, so that the tests of hung bots are quick.
SHORT = Limits(move_ms=200, build_ms=200, total_ms=5_000)


class Bot(Recursive):
    """A good player for the test bots to break."""

    @classmethod
    def get_name(cls):
        return cls.__name__


class Crashes(Bot):
    def choose_move(self, state):
        raise RuntimeError("boom")


class Exits(Bot):
    def choose_move(self, state):
        raise SystemExit(3)


class Dies(Bot):
    def choose_move(self, state):
        os._exit(7)


class Illegal(Bot):
    def choose_move(self, state):
        return (2, 0)


class BadRepr(Bot):
    def choose_move(self, state):
        return self

    def __repr__(self):
        raise RuntimeError("no repr")


class Hangs(Bot):
    def choose_move(self, state):
        while True:
            pass


class HangsLater(Bot):
    def choose_move(self, state):
        while state.moves == 2:
            pass
        return super().choose_move(state)


class Slow(Bot):
    def choose_move(self, state):
        time.sleep(0.05)
        return super().choose_move(state)


class Circles(Bot):
    def choose_move(self, state):
        return (0, 1) if 1 in state.pegs[0] else (1, 0)


class CrashesAtBirth(Bot):
    @classmethod
    def create(cls, seed):
        raise RuntimeError("boom")


class HangsAtBirth(Bot):
    @classmethod
    def create(cls, seed):
        while True:
            pass


class Mutates(Bot):
    def choose_move(self, state):
        object.__setattr__(state, "cost", -1000)
        return super().choose_move(state)


class LeavesAThread(Bot):
    def choose_move(self, state):
        threading.Thread(target=time.sleep, args=(60,)).start()
        return super().choose_move(state)


@pytest.mark.parametrize("use_subprocess", [True, False])
def test_a_good_game(use_subprocess):
    result = play_game(Bot, START, use_subprocess=use_subprocess)
    assert (result.result, result.cost, result.moves, result.optimal) == (ev.SOLVED, 4, 3, 4)
    assert result.score == 100
    assert result.avg_move_ms is not None and result.avg_move_ms >= 0


@pytest.mark.parametrize("use_subprocess", [True, False])
@pytest.mark.parametrize(("cls", "expected"), [
    (Crashes, ev.ERROR), (Exits, ev.ERROR), (Illegal, ev.ILLEGAL_MOVE), (BadRepr, ev.ILLEGAL_MOVE),
    (CrashesAtBirth, ev.BUILD_ERROR),
])
def test_bad_bots_end_their_game_unsolved(cls, expected, use_subprocess):
    result = play_game(cls, START, use_subprocess=use_subprocess)
    assert (result.result, result.score) == (expected, 0)


@pytest.mark.parametrize(("cls", "expected", "moves"), [
    (Hangs, ev.MOVE_TIMEOUT, 0), (HangsLater, ev.MOVE_TIMEOUT, 2), (HangsAtBirth, ev.BUILD_TIMEOUT, 0),
])
def test_hung_bots_are_killed_soon(cls, expected, moves):
    begin = time.monotonic()
    result = play_game(cls, START, limits=SHORT)
    assert time.monotonic() - begin < 3
    assert (result.result, result.moves, result.score) == (expected, moves, 0)


def test_a_bot_that_kills_its_process_is_survived():
    result = play_game(Dies, START)
    assert result.result == ev.ERROR and "7" in result.detail


def test_a_forgotten_thread_does_not_block_the_run():
    begin = time.monotonic()
    assert play_game(LeavesAThread, START).result == ev.SOLVED
    assert time.monotonic() - begin < 5


@pytest.mark.parametrize("use_subprocess", [True, False])
def test_the_limit_applies_to_each_move(use_subprocess):
    late = play_game(Slow, START, limits=Limits(move_ms=10), use_subprocess=use_subprocess)
    assert (late.result, late.moves) == (ev.MOVE_TIMEOUT, 0)
    # Three moves of 50 ms are fine with a limit of 1000 ms per move ...
    assert play_game(Slow, START, use_subprocess=use_subprocess).result == ev.SOLVED
    # ... but not if the whole game is limited to 70 ms.
    total = play_game(Slow, START, limits=Limits(total_ms=70), use_subprocess=use_subprocess)
    assert (total.result, total.moves) == (ev.TOTAL_TIMEOUT, 1)


@pytest.mark.parametrize("use_subprocess", [True, False])
def test_walking_in_circles_ends_with_the_total_time(use_subprocess):
    begin = time.monotonic()
    result = play_game(Circles, START, limits=Limits(total_ms=300), use_subprocess=use_subprocess)
    assert time.monotonic() - begin < 2
    assert (result.result, result.score) == (ev.TOTAL_TIMEOUT, 0)


def test_no_limits():
    assert play_game(Slow, START, limits=ev.UNLIMITED).result == ev.SOLVED


def test_a_bot_cannot_change_the_real_state():
    assert play_game(Mutates, START, use_subprocess=False).cost == 4


def test_score_is_proportional_to_the_optimal_cost():
    assert ev.score(10, 10) == 100
    assert ev.score(10, 20) == 50
    assert ev.score(10, 40) == 25


def test_a_game_too_large_to_score_can_still_be_played():
    start = create_state(Level("x", pegs=4, discs=10))
    result = play_game(Bot, start, use_subprocess=False)
    assert result.result == ev.SOLVED and result.optimal is None


# --- the whole evaluation --------------------------------------------------- #

def _registry(*classes):
    registry = Registry()
    for cls in classes:
        registry.register(cls(), origin="test")
    return registry


def _run(*classes, **options):
    options.setdefault("use_subprocess", False)
    options.setdefault("levels", LEVELS)
    options.setdefault("games", 1)
    return run_evaluation(_registry(*classes), **options)


def test_the_results_file():
    board = _run(Random, Bot, games=2, now=lambda: datetime(2027, 1, 2, tzinfo=timezone.utc))
    assert json.loads(json.dumps(board, allow_nan=False)) == board
    assert board["generated_at"] == "2027-01-02T00:00:00Z"
    assert [lv["name"] for lv in board["levels"]] == ["easy", "medium", "hard"]
    assert [row["player"] for row in board["standings"]] == ["Bot", "random"]
    assert len(board["games"]) == 2 * 3 * 2 and len(board["level_results"]) == 2 * 3
    assert board["players"][0]["origin"] == "test"
    best = board["standings"][0]
    assert (best["rank"], best["games"], best["solved"], best["failures"]) == (1, 6, 6, 0)
    per_level = [row["score"]["mean"] for row in board["level_results"] if row["player"] == "Bot"]
    assert best["score"] == pytest.approx(sum(per_level) / 3, abs=0.002)
    assert per_level[0] == 100


def test_every_bot_plays_the_same_games():
    board = _run(Random, Bot, games=3, seed=7)

    def puzzles(name):
        return [(g["level"], g["seed"], g["optimal"]) for g in board["games"] if g["player"] == name]

    assert puzzles("Bot") == puzzles("random")
    assert [seed for level, seed, _ in puzzles("Bot") if level == "hard"] == [7, 8, 9]


def test_random_starts_are_played_many_more_times():
    board = _run(Bot, games=None)
    assert [level["games"] for level in board["levels"]] == [3, 3, 50]
    assert len(board["games"]) == 56


def test_the_statistics_of_a_level():
    board = _run(Bot, games=4, levels=LEVELS[2:])
    scores = [game["score"] for game in board["games"]]
    stats = board["level_results"][0]["score"]
    assert (stats["min"], stats["max"]) == (min(scores), max(scores))
    assert stats["mean"] == pytest.approx(statistics.fmean(scores), abs=0.002)
    assert stats["std"] == pytest.approx(statistics.pstdev(scores), abs=0.002)
    assert set(board["level_results"][0]["move_ms"]) == {"mean", "std", "min", "max"}


def test_a_bot_that_never_moves_has_no_time():
    board = _run(Crashes)
    assert board["standings"][0]["avg_move_ms"] is None
    assert board["level_results"][0]["move_ms"]["mean"] is None


def test_time_never_decides_the_ranking():
    """Equal scores share the rank, whatever their time."""
    board = _run(Slow, Bot, Random, levels=LEVELS[:1], games=1)
    ranks = {row["player"]: row["rank"] for row in board["standings"]}
    assert ranks == {"Bot": 1, "Slow": 1, "random": 3}


def test_a_failure_is_counted_and_explained():
    board = _run(Crashes, games=1, levels=LEVELS[:1])
    assert board["standings"][0]["failures"] == 1
    assert "boom" in board["games"][0]["detail"]


@pytest.mark.parametrize("options", [
    {"games": 0}, {"levels": ()}, {"levels": (LEVELS[0], LEVELS[0])},
    {"levels": (Level("big", pegs=4, discs=12),)},
])
def test_impossible_evaluations_are_rejected(options):
    with pytest.raises(ValueError):
        _run(Bot, **options)


def test_nobody_to_evaluate():
    with pytest.raises(ValueError):
        _run()


# --- command line ------------------------------------------------------------ #

ARGS = ["--no-subprocess", "--games", "1", "--level", "easy", "--player", "recursive"]


def test_the_command_writes_the_file(tmp_path, capsys):
    out = tmp_path / "new" / "scores.json"
    assert ev.main([*ARGS, "--out", str(out)]) == 0
    assert json.loads(out.read_text())["standings"][0]["score"] == 100
    assert "recursive" in capsys.readouterr().out


@pytest.mark.parametrize("extra", [
    ["--player", "nobody"], ["--move-time", "0"], ["--games", "0"],
    ["--builtin-manifest", "missing.yaml"],
])
def test_the_command_explains_mistakes(extra, tmp_path, capsys):
    out = tmp_path / "scores.json"
    assert ev.main([*ARGS, "--out", str(out), *extra]) == 1
    assert "error:" in capsys.readouterr().err
    assert not out.exists()
