"""Evaluation: every bot plays the same games, and is measured on two criteria.

* **Score**, from 0 to 100: ``100 * optimal cost / cost paid``, or 0 if the game
  was not solved. It decides the ranking.
* **Time per move**, reported next to the score. It never changes the ranking.

**Robustness (not security) is the goal.** A bot may crash, hang or return an
illegal move. Its game then ends unsolved, the reason is recorded in the results,
and the evaluation continues.

## Time limits

Three independent limits, in [`Limits`][hanoiarena.evaluation.Limits]:

* ``build_ms`` covers [`create`][hanoiarena.player.Player.create], the start of the game;
* ``move_ms`` covers **each** ``choose_move`` call, the first one included;
* ``total_ms`` covers the whole game, from start to end.

## Why one process per game

A game runs in **one forked child process**. Python cannot stop a thread that
hangs, but it can kill a process. The child writes to shared memory what it is
doing and since when, *before* it enters the bot's code. The parent watches that
memory and kills the child as soon as a limit is passed, so a hung bot costs one
second, not a whole game.

Where ``fork`` is not available, games run in-process: a late answer still ends
the game, but a bot that never answers cannot be interrupted.
"""

from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import queue as queue_mod
import statistics
import sys
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol

from . import game
from .game import State
from .levels import LEVELS, START_RANDOM, Level, create_state
from .manifest import (
    BUILTIN,
    BUILTIN_MANIFEST,
    CUSTOM,
    CUSTOM_MANIFEST,
    ManifestError,
    load_players,
)
from .player import Player
from .solver import can_solve, optimal_cost

if TYPE_CHECKING:
    # Only the concrete contexts declare `Process`, and this one is POSIX only,
    # which is exactly where the fork path applies.
    from multiprocessing.context import ForkContext

    from .registry import Registry

#: Time allowed for each move, in milliseconds.
DEFAULT_MOVE_MS = 1_000
#: Time allowed for :meth:`~hanoiarena.player.Player.create`, in milliseconds.
DEFAULT_BUILD_MS = 1_000
#: Time allowed for everything a bot does in one game, in milliseconds.
DEFAULT_TOTAL_MS = 30_000
#: Games on a level with a fixed start. Few, because they are all the same puzzle.
FIXED_START_GAMES = 3
#: Games on a level with a random start.
RANDOM_START_GAMES = 50

#: One JSON object of the results file, documented in ``docs/game/advanced/scoreboard.md``.
JsonDict = dict[str, Any]

#: The game was solved.
SOLVED = "solved"
#: One move took too long.
MOVE_TIMEOUT = "move_timeout"
#: The whole game took too long.
TOTAL_TIMEOUT = "total_timeout"
#: The bot returned something that is not a legal move.
ILLEGAL_MOVE = "illegal_move"
#: The bot raised an exception, or its process died.
ERROR = "error"
#: ``create`` took too long.
BUILD_TIMEOUT = "build_timeout"
#: ``create`` raised an exception.
BUILD_ERROR = "build_error"
#: Every value :attr:`GameResult.result` may take.
RESULTS = (
    SOLVED, MOVE_TIMEOUT, TOTAL_TIMEOUT, ILLEGAL_MOVE, ERROR, BUILD_TIMEOUT, BUILD_ERROR,
)
#: Results where the bot broke a rule. Running out of the total time does not:
#: that is only a bot that did not find the solution.
FAILURES = tuple(r for r in RESULTS if r not in (SOLVED, TOTAL_TIMEOUT))

_MS_PER_SECOND = 1000.0
_ROUND_DIGITS = 3
#: Longest description of something a bot returned or raised.
_MAX_DETAIL = 200
#: How often the parent checks on the child.
_POLL_S = 0.05
#: How long a child may take to exit once its game is over.
_EXIT_S = 1.0
#: Extra wall time before killing a child. The child normally detects a late
#: answer by itself; the parent acts only when there is no answer.
_KILL_GRACE_MS = 250.0


# --------------------------------------------------------------------------- #
# Data                                                                         #
# --------------------------------------------------------------------------- #

@dataclass(frozen=True)
class Limits:
    """The time a bot is allowed. ``None`` disables a limit.

    Attributes:
        move_ms: milliseconds for each move, the first one included.
        build_ms: milliseconds for :meth:`~hanoiarena.player.Player.create`.
        total_ms: milliseconds for the whole game.
    """

    move_ms: float | None = DEFAULT_MOVE_MS
    build_ms: float | None = DEFAULT_BUILD_MS
    total_ms: float | None = DEFAULT_TOTAL_MS


#: No time limits at all.
UNLIMITED = Limits(move_ms=None, build_ms=None, total_ms=None)


@dataclass
class GameResult:
    """What happened in one game.

    Attributes:
        player: name of the bot.
        start: the starting state.
        result: how it ended; one of :data:`RESULTS`.
        cost: cost paid.
        moves: moves made.
        optimal: least cost that solves the game, or ``None`` if unknown.
        avg_move_ms: mean time of the finished moves, in milliseconds, or ``None``
            if there are none.
        detail: human-readable explanation of a failure.
    """

    player: str
    start: State
    result: str
    cost: int = 0
    moves: int = 0
    optimal: int | None = None
    avg_move_ms: float | None = None
    detail: str = ""

    @property
    def score(self) -> float:
        """Score of the game, from 0 to 100; see :func:`score`."""
        if self.result != SOLVED or self.optimal is None:
            return 0.0
        return score(self.optimal, self.cost)


def score(optimal: int, cost: int) -> float:
    """Return the score of a solved game: 100 is perfect, 50 costs twice as much."""
    return 100.0 if cost <= optimal else 100.0 * optimal / cost


# --------------------------------------------------------------------------- #
# Playing one game                                                             #
# --------------------------------------------------------------------------- #

class _Buffer(Protocol):
    """Numbers that can be read and written by index: a list or a shared array."""

    def __getitem__(self, index: int) -> float: ...

    def __setitem__(self, index: int, value: float) -> None: ...


# What the child publishes. `_STARTED` (the game) and `_SINCE` (the current call)
# are time.monotonic() values, which on POSIX is the same clock in every process.
_PHASE, _STARTED, _SINCE, _MOVES, _COST, _THINK_MS = range(6)
_SLOTS = 6

# Values of `_PHASE`. The bot's code runs only in the last two.
_ENGINE, _BUILDING, _MOVING = range(3)


def _enter(progress: _Buffer, phase: int) -> None:
    """Record that the bot's code is about to run."""
    progress[_SINCE] = time.monotonic()
    progress[_PHASE] = phase


def _leave(progress: _Buffer) -> float:
    """Record that the bot's code returned, and return how long it took, in ms."""
    progress[_PHASE] = _ENGINE
    return _ms_since(progress[_SINCE])


def _ms_since(instant: float) -> float:
    """Return the milliseconds passed since a time.monotonic() value."""
    return (time.monotonic() - instant) * _MS_PER_SECOND


def _average(progress: _Buffer) -> float | None:
    """Return the mean time of the moves made so far, or ``None``."""
    return progress[_THINK_MS] / progress[_MOVES] if progress[_MOVES] else None


def _overdue(phase: int, elapsed: float, total: float, limits: Limits) -> tuple[str, str] | None:
    """Return ``(result, detail)`` if a time limit is passed, else ``None``.

    Args:
        phase: ``_BUILDING`` or ``_MOVING``.
        elapsed: milliseconds of this call.
        total: milliseconds of the whole game, this call included.
        limits: the limits in force.
    """
    if phase == _BUILDING and limits.build_ms is not None and elapsed > limits.build_ms:
        return BUILD_TIMEOUT, f"create() took more than {limits.build_ms:g} ms"
    if phase == _MOVING and limits.move_ms is not None and elapsed > limits.move_ms:
        return MOVE_TIMEOUT, f"a move took more than {limits.move_ms:g} ms"
    if limits.total_ms is not None and total > limits.total_ms:
        return TOTAL_TIMEOUT, f"the game took more than {limits.total_ms:g} ms"
    return None


def _describe(value: object) -> str:
    """Return ``repr(value)``, short, and safe even if the bot broke it."""
    try:
        text = repr(value)
    except Exception:
        text = f"<{type(value).__name__}>"
    return text if len(text) <= _MAX_DETAIL else text[:_MAX_DETAIL] + "..."


def _play(cls: type[Player], seed: int, start: State, limits: Limits, progress: _Buffer) -> GameResult:
    """Play one game. The only game loop: used in the child and in-process.

    Never raises because of the bot: anything it does wrong ends the game.
    """
    state = start
    progress[_STARTED] = time.monotonic()

    def end(result: str, detail: str = "") -> GameResult:
        return GameResult(
            player=cls.get_name(), start=start, result=result, cost=state.cost,
            moves=state.moves, avg_move_ms=_average(progress), detail=detail,
        )

    _enter(progress, _BUILDING)
    try:
        player = cls.create(seed=seed)
    except (Exception, SystemExit) as exc:
        _leave(progress)
        return end(BUILD_ERROR, f"create() raised {_describe(exc)}")
    late = _overdue(_BUILDING, _leave(progress), _ms_since(progress[_STARTED]), limits)
    if late:
        return end(*late)

    while not game.is_solved(state):
        _enter(progress, _MOVING)
        try:
            # A copy, so that not even a bot that bypasses immutability can
            # change the real game.
            move = player.choose_move(replace(state))
        except (Exception, SystemExit) as exc:
            _leave(progress)
            return end(ERROR, f"choose_move() raised {_describe(exc)}")
        elapsed = _leave(progress)
        late = _overdue(_MOVING, elapsed, _ms_since(progress[_STARTED]), limits)
        if late:
            return end(*late)
        if not game.is_legal(state, move):
            return end(ILLEGAL_MOVE, f"illegal move {_describe(move)} for pegs {state.pegs}")
        state = game.apply_move(state, move)
        progress[_THINK_MS] += elapsed
        progress[_MOVES], progress[_COST] = state.moves, state.cost

    return end(SOLVED)


def _worker(  # pragma: no cover - runs only in a child process
    results: mp.Queue[GameResult],
    cls: type[Player], seed: int, start: State, limits: Limits, progress: _Buffer,
) -> None:
    """Child entry point: play one game and hand the result back."""
    results.put(_play(cls, seed, start, limits, progress))


def _fork_context() -> ForkContext | None:
    """Return a ``fork`` context, or ``None`` where forking is unavailable.

    ``spawn`` cannot replace it: player classes are loaded from files by the
    manifest, and a fresh interpreter could not find them.
    """
    try:
        return mp.get_context("fork")
    except ValueError:  # pragma: no cover - non-fork platforms
        return None


def _play_forked(
    ctx: ForkContext, cls: type[Player], seed: int, start: State, limits: Limits
) -> GameResult:
    """Play one game in a child process, and kill it if it does not answer in time."""
    progress = ctx.Array("d", _SLOTS, lock=False)
    results: mp.Queue[GameResult] = ctx.Queue()
    process = ctx.Process(
        target=_worker, args=(results, cls, seed, start, limits, progress), daemon=True
    )
    process.start()

    verdict: tuple[str, str] | None = None
    while verdict is None:
        alive = process.is_alive()  # read before the queue: it may finish in between
        try:
            result = results.get(timeout=_POLL_S)
            process.join(timeout=_EXIT_S)
            if process.is_alive():  # the bot left a thread running
                process.kill()
                process.join()
            return result
        except queue_mod.Empty:
            pass
        if not alive:
            verdict = (ERROR, f"the process of the bot ended with code {process.exitcode}")
            break
        phase = int(progress[_PHASE])
        if phase != _ENGINE:
            verdict = _overdue(
                phase,
                _ms_since(progress[_SINCE]) - _KILL_GRACE_MS,
                _ms_since(progress[_STARTED]) - _KILL_GRACE_MS,
                limits,
            )

    process.kill()  # not terminate(): a bot can ignore that one
    process.join()
    return GameResult(
        player=cls.get_name(), start=start, result=verdict[0], detail=verdict[1],
        cost=int(progress[_COST]), moves=int(progress[_MOVES]), avg_move_ms=_average(progress),
    )


def play_game(
    player: type[Player],
    start: State,
    *,
    seed: int = 0,
    limits: Limits | None = None,
    use_subprocess: bool = True,
) -> GameResult:
    """Let one bot play one game. Never raises because of the bot.

    Args:
        player: the bot's class. A new instance is built for the game.
        start: the state to play from; see :func:`hanoiarena.levels.create_state`.
        seed: given to :meth:`~hanoiarena.player.Player.create`.
        limits: time limits; defaults to :class:`Limits`.
        use_subprocess: play in a child process that can be killed. ``False`` is
            faster, but a bot that never answers blocks the program.

    Returns:
        The finished game, with its score if the optimal cost can be computed.
    """
    limits = Limits() if limits is None else limits
    ctx = _fork_context() if use_subprocess else None
    if ctx is None:
        result = _play(player, seed, start, limits, [0.0] * _SLOTS)
    else:
        result = _play_forked(ctx, player, seed, start, limits)
    if can_solve(start):
        result.optimal = optimal_cost(start)
    return result


# --------------------------------------------------------------------------- #
# Evaluating every bot                                                         #
# --------------------------------------------------------------------------- #

def _mean(values: Sequence[float]) -> float:
    """Return the mean of ``values``, or 0 if there are none."""
    return statistics.fmean(values) if values else 0.0


def _round(value: float) -> float:
    return round(value, _ROUND_DIGITS)


def _stats(values: Sequence[float]) -> JsonDict:
    """Return mean, standard deviation, minimum and maximum, or nulls if empty."""
    if not values:
        return {"mean": None, "std": None, "min": None, "max": None}
    return {
        "mean": _round(_mean(values)),
        "std": _round(statistics.pstdev(values)),
        "min": _round(min(values)),
        "max": _round(max(values)),
    }


def _game_row(level: Level, seed: int, result: GameResult) -> JsonDict:
    """Return the JSON of one game. Its level and seed are enough to repeat it."""
    return {
        "player": result.player,
        "level": level.name,
        "seed": seed,
        "result": result.result,
        "detail": result.detail,
        "score": _round(result.score),
        "cost": result.cost,
        "optimal": result.optimal,
        "moves": result.moves,
        "avg_move_ms": None if result.avg_move_ms is None else _round(result.avg_move_ms),
    }


def _level_row(player: str, level: Level, rows: Sequence[JsonDict]) -> JsonDict:
    """Return the statistics of one bot on one level, over its games."""
    return {
        "player": player,
        "level": level.name,
        "games": len(rows),
        "solved": sum(row["result"] == SOLVED for row in rows),
        "failures": sum(row["result"] in FAILURES for row in rows),
        "score": _stats([row["score"] for row in rows]),
        "move_ms": _stats([row["avg_move_ms"] for row in rows if row["avg_move_ms"] is not None]),
    }


def _rank(rows: list[JsonDict]) -> list[JsonDict]:
    """Sort rows by score and number them. Equal scores share the same rank."""
    rows.sort(key=lambda row: (-row["score"], row["player"]))
    for index, row in enumerate(rows):
        tied = index > 0 and row["score"] == rows[index - 1]["score"]
        row["rank"] = rows[index - 1]["rank"] if tied else index + 1
    return rows


def games_for(level: Level) -> int:
    """Return how many games a bot plays on ``level`` in the evaluation."""
    return RANDOM_START_GAMES if level.start == START_RANDOM else FIXED_START_GAMES


def run_evaluation(
    registry: Registry,
    *,
    levels: Sequence[Level] = LEVELS,
    games: int | None = None,
    seed: int = 0,
    limits: Limits | None = None,
    use_subprocess: bool = True,
    now: Callable[[], datetime] | None = None,
) -> JsonDict:
    """Let every bot play the same games and return the results.

    The score of a bot is the mean of its mean score on each level, so every
    level counts the same, however many games it has. Its time per move is
    averaged in the same way.

    Args:
        registry: the players to evaluate.
        levels: the levels to play.
        games: games on each level; by default, what :func:`games_for` says.
        seed: seed of the first game of each level. The next ones follow it.
        limits: time limits; defaults to :class:`Limits`.
        use_subprocess: see :func:`play_game`.
        now: clock used for ``generated_at``; tests replace it.

    Returns:
        The JSON-serializable content of the scoreboard.

    Raises:
        ValueError: if there is nothing to play, level names repeat, or a level
            is too large for its optimal cost to be known.
    """
    if not len(registry):
        raise ValueError("there are no players to evaluate")
    if games is not None and games < 1:
        raise ValueError(f"games must be at least 1, got {games}")
    if not levels or len({level.name for level in levels}) != len(levels):
        raise ValueError("levels must not be empty, and their names must be unique")
    limits = Limits() if limits is None else limits
    now = now or (lambda: datetime.now(timezone.utc))

    seeds = {level.name: range(seed, seed + (games or games_for(level))) for level in levels}
    for level in levels:
        if not can_solve(create_state(level, seed)):
            raise ValueError(f"level {level.name!r} is too large to be scored")

    standings: list[JsonDict] = []
    level_rows: list[JsonDict] = []
    game_rows: list[JsonDict] = []
    for player in registry.all():
        cls = type(player)
        own_levels: list[JsonDict] = []
        played: list[JsonDict] = []
        for level in levels:
            rows: list[JsonDict] = []
            for s in seeds[level.name]:
                result = play_game(
                    cls, create_state(level, s), seed=s, limits=limits, use_subprocess=use_subprocess
                )
                rows.append(_game_row(level, s, result))
            played += rows
            own_levels.append(_level_row(player.name, level, rows))
        level_rows += own_levels
        game_rows += played
        times = [
            row["move_ms"]["mean"] for row in own_levels if row["move_ms"]["mean"] is not None
        ]
        standings.append({
            "player": player.name,
            "score": _round(_mean([row["score"]["mean"] for row in own_levels])),
            "avg_move_ms": _round(_mean(times)) if times else None,
            **{key: sum(row[key] for row in own_levels) for key in ("games", "solved", "failures")},
        })

    return {
        "generated_at": now().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "config": {
            "seed": seed,
            "move_time_ms": limits.move_ms,
            "build_time_ms": limits.build_ms,
            "total_time_ms": limits.total_ms,
        },
        "levels": [
            {
                "name": level.name, "pegs": level.pegs, "discs": level.discs,
                "start": level.start, "games": len(seeds[level.name]),
            }
            for level in levels
        ],
        "players": [
            {
                "name": player.name, "icon": player.get_icon(), "authors": player.get_authors(),
                "description": player.get_description(), "origin": registry.origin(player.name),
            }
            for player in registry.all()
        ],
        "standings": _rank(standings),
        "level_results": level_rows,
        "games": game_rows,
    }


# --------------------------------------------------------------------------- #
# Command line                                                                 #
# --------------------------------------------------------------------------- #

def _build_arg_parser() -> argparse.ArgumentParser:
    """Build the ``hanoi-evaluate`` argument parser."""
    parser = argparse.ArgumentParser(
        prog="hanoi-evaluate", description="Evaluate every Hanoi Arena player.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out", default="results/leaderboard.json", help="File to write.")
    parser.add_argument(
        "--builtin-manifest", default=str(BUILTIN_MANIFEST), help="Manifest of the reference players."
    )
    parser.add_argument(
        "--custom-manifest", default=str(CUSTOM_MANIFEST), help="Manifest of the submitted players."
    )
    parser.add_argument(
        "--player", action="append", metavar="NAME",
        help="Evaluate only this player. Repeat it for several.",
    )
    parser.add_argument(
        "--level", action="append", metavar="NAME", choices=[level.name for level in LEVELS],
        help="Play only this level. Repeat it for several.",
    )
    parser.add_argument(
        "--games", type=int,
        help=f"Games on each level. By default, {FIXED_START_GAMES} with a fixed start and "
             f"{RANDOM_START_GAMES} with a random one.",
    )
    parser.add_argument("--seed", type=int, default=0, help="First seed of the random starts.")
    parser.add_argument(
        "--move-time", type=float, default=DEFAULT_MOVE_MS / _MS_PER_SECOND,
        help="Seconds allowed for each move.",
    )
    parser.add_argument(
        "--build-time", type=float, default=DEFAULT_BUILD_MS / _MS_PER_SECOND,
        help="Seconds allowed to build the player.",
    )
    parser.add_argument(
        "--total-time", type=float, default=DEFAULT_TOTAL_MS / _MS_PER_SECOND,
        help="Seconds allowed for a whole game.",
    )
    parser.add_argument(
        "--no-subprocess", action="store_true",
        help="Play in this process. Faster, but a bot that never answers blocks the run.",
    )
    return parser


def _select(registry: Registry, names: Sequence[str] | None) -> Registry:
    """Return a registry with only ``names``, or ``registry`` itself if none are given."""
    if not names:
        return registry
    from .registry import Registry as RegistryClass

    unknown = sorted(set(names) - set(registry.names()))
    if unknown:
        raise ValueError(f"unknown players {unknown}; choose from {registry.names()}")
    chosen = RegistryClass()
    for name in registry.names():
        if name in names:
            chosen.register(registry.get(name), origin=registry.origin(name))
    return chosen


def main(argv: list[str] | None = None) -> int:
    """Load the players, evaluate them and write the scoreboard.

    Returns:
        ``0`` on success, ``1`` on a configuration or manifest error.
    """
    args = _build_arg_parser().parse_args(argv)
    seconds = (args.move_time, args.build_time, args.total_time)
    try:
        if min(seconds) <= 0:
            raise ValueError("every time limit must be greater than 0")
        move_ms, build_ms, total_ms = (value * _MS_PER_SECOND for value in seconds)
        registry = _select(
            load_players({BUILTIN: args.builtin_manifest, CUSTOM: args.custom_manifest}),
            args.player,
        )
        board = run_evaluation(
            registry,
            levels=[lv for lv in LEVELS if not args.level or lv.name in args.level],
            games=args.games,
            seed=args.seed,
            limits=Limits(move_ms=move_ms, build_ms=build_ms, total_ms=total_ms),
            use_subprocess=not args.no_subprocess,
        )
    except (ManifestError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(board, indent=2) + "\n", encoding="utf-8")

    print(f"Ranking (written to {out}):")
    for row in board["standings"]:
        print(
            f"  {row['rank']}. {row['player']:<20} score {row['score']:7.3f}   "
            f"solved {row['solved']}/{row['games']}   failures {row['failures']}   "
            f"{row['avg_move_ms'] or 0:.3f} ms/move"
        )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
