"""Thin Python bridge exposed to the browser (via Pyodide).

The web page calls into this module so that the *same* Python rules, starting
states, costs, scores and players run in the browser exactly as they do in the
evaluation. There is no duplicated game logic in JavaScript.

Everything crosses the Python<->JS boundary as **JSON strings**: a state is
``State.to_dict()`` and a move is ``[from_peg, to_peg]``. Every function answers
``{"ok": value}``, or ``{"error": message}`` if what it received is not valid.

A bot plays under the same limits as in the evaluation, with one difference: the
browser has a single thread and cannot interrupt a bot, so a time limit is
checked **after** the bot answers. A bot that never answers freezes the page.
"""

from __future__ import annotations

import functools
import json
import re
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from typing import Any, ParamSpec

from hanoiarena import game, solver
from hanoiarena.evaluation import (
    BUILD_ERROR,
    BUILD_TIMEOUT,
    ERROR,
    ILLEGAL_MOVE,
    MOVE_TIMEOUT,
    SOLVED,
    TOTAL_TIMEOUT,
    Limits,
    score,
)
from hanoiarena.game import State
from hanoiarena.levels import LEVELS, Level, create_state
from hanoiarena.manifest import BUILTIN, CUSTOM, load_players
from hanoiarena.player import Player
from hanoiarena.registry import Registry

#: One JSON object, as it is sent to the page.
JsonDict = dict[str, Any]
P = ParamSpec("P")

#: Most discs offered in the page, for each number of pegs. With 3 pegs the limit
#: is what a person can read and play; with 4, what the solver can score.
MAX_DISCS = {3: 10, 4: solver.MAX_SEARCH_DISCS}
#: Most moves of a shared replay: two characters each, in a link.
MAX_REPLAY_MOVES = 2_000
#: The start of a custom game where the person places every disc.
START_POSITION = "position"
#: Time limits of a bot; the same as in the evaluation.
LIMITS = Limits()

_MS_PER_SECOND = 1000.0
#: Longest description of something a bot returned or raised.
_MAX_DETAIL = 200


@dataclass
class _BotGame:
    """The bot that is playing: its own instance, and the time it has spent."""

    player: Player
    spent_ms: float


_REGISTRY: Registry | None = None
_BOT: _BotGame | None = None


def _as_json(function: Callable[P, Any]) -> Callable[P, str]:
    """Make ``function`` answer in JSON, and report a ``ValueError`` as an error."""

    @functools.wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> str:
        try:
            answer = {"ok": function(*args, **kwargs)}
        except ValueError as exc:
            answer = {"error": str(exc)}
        return json.dumps(answer)

    return wrapper


def _require_registry() -> Registry:
    """Return the loaded registry, or fail with an actionable message."""
    if _REGISTRY is None:
        raise RuntimeError("webglue.init(base_dir) must be called before using the bridge")
    return _REGISTRY


def _player_class(name: object) -> type[Player]:
    """Return the class of the registered player ``name``."""
    registry = _require_registry()
    if not isinstance(name, str) or name not in registry:
        raise ValueError("unknown player")
    return type(registry.get(name))


# --------------------------------------------------------------------------- #
# What can be played                                                           #
# --------------------------------------------------------------------------- #

@_as_json
def init(base_dir: str) -> int:
    """Load the players from the manifests under ``base_dir``; return how many."""
    global _REGISTRY, _BOT
    _BOT = None
    _REGISTRY = load_players(
        {
            BUILTIN: f"{base_dir}/players/{BUILTIN}/players.yaml",
            CUSTOM: f"{base_dir}/players/{CUSTOM}/players.yaml",
        },
        registry=Registry(),
    )
    return len(_REGISTRY)


@_as_json
def players() -> list[JsonDict]:
    """Return the name, icon, authors and description of every player."""
    return [
        {
            "name": p.get_name(),
            "icon": p.get_icon(),
            "authors": p.get_authors(),
            "description": p.get_description(),
        }
        for p in _require_registry().all()
    ]


@_as_json
def setup() -> JsonDict:
    """Return the levels and the sizes the page can offer."""
    return {
        "levels": [
            {"name": lv.name, "pegs": lv.pegs, "discs": lv.discs, "start": lv.start} for lv in LEVELS
        ],
        "max_discs": MAX_DISCS,
        "max_replay_moves": MAX_REPLAY_MOVES,
    }


# --------------------------------------------------------------------------- #
# Playing                                                                      #
# --------------------------------------------------------------------------- #

def _start(config: Mapping[str, Any]) -> State:
    """Return the starting state of ``config``, which may come from a shared link.

    Its keys are ``pegs``, ``discs``, ``start``, ``player`` (the name of a bot, or
    empty for a person), and ``seed``. If ``start`` is ``"position"``, the key
    ``position`` holds the peg of each disc, from the smallest to the largest.
    """
    pegs, discs, seed = (config.get(key) for key in ("pegs", "discs", "seed"))
    if type(pegs) is not int or pegs not in MAX_DISCS:
        raise ValueError(f"choose {' or '.join(map(str, MAX_DISCS))} pegs")
    if type(discs) is not int or not 1 <= discs <= MAX_DISCS[pegs]:
        raise ValueError(f"with {pegs} pegs, choose from 1 to {MAX_DISCS[pegs]} discs")
    if type(seed) is not int:
        raise ValueError("the seed must be a whole number")
    if config.get("player"):
        _player_class(config["player"])
    if config.get("start") != START_POSITION:
        return create_state(Level("custom", pegs, discs, start=config.get("start", "")), seed)
    where = config.get("position")
    if not isinstance(where, list) or len(where) != discs or any(
        type(peg) is not int or not 0 <= peg < pegs for peg in where
    ):
        raise ValueError("choose a peg for every disc")
    state = game.new_state(
        [[disc for disc in range(discs, 0, -1) if where[disc - 1] == peg] for peg in range(pegs)]
    )
    if game.is_solved(state):
        raise ValueError("the tower is already on the last peg")
    return state


def _view(state: State) -> JsonDict:
    """Return a state with everything the page would otherwise have to deduce."""
    solved = game.is_solved(state)
    return {
        "state": state.to_dict(),
        "legal": [] if solved else game.legal_moves(state),
        "result": SOLVED if solved else None,
    }


def _read(state_json: str) -> State:
    return game.state_from_dict(json.loads(state_json))


@_as_json
def new_game(config_json: str) -> JsonDict:
    """Return the view of the starting state; see :func:`_start` for ``config``."""
    return _view(_start(json.loads(config_json)))


@_as_json
def describe(state_json: str) -> JsonDict:
    """Return the view of a state."""
    return _view(_read(state_json))


@_as_json
def play(state_json: str, move_json: str) -> JsonDict:
    """Return the view after a move. An illegal move is an error."""
    return _view(game.apply_move(_read(state_json), json.loads(move_json)))


@_as_json
def hint(state_json: str) -> game.Move:
    """Return a move that starts a cheapest solution."""
    return solver.optimal_move(_read(state_json))


@_as_json
def grade(start_json: str, end_json: str) -> JsonDict:
    """Return the optimal cost of a finished game, and its score from 0 to 100."""
    end = _read(end_json)
    optimal = solver.optimal_cost(_read(start_json))
    return {"optimal": optimal, "score": score(optimal, end.cost) if game.is_solved(end) else 0.0}


@_as_json
def replay(config_json: str, moves: str) -> JsonDict:
    """Play a shared game again, checking every move.

    Args:
        config_json: see :func:`_start`.
        moves: two digits for each move, ``from_peg`` and ``to_peg``.

    Returns:
        ``{"moves", "states", "view"}``: the moves, every state from the first to
        the last, and the view of the last one.
    """
    if len(moves) > 2 * MAX_REPLAY_MOVES or not re.fullmatch(r"([0-3][0-3])*", moves):
        raise ValueError("the moves of the link are not valid")
    pairs = [(int(source), int(dest)) for source, dest in zip(moves[::2], moves[1::2], strict=True)]
    states = [_start(json.loads(config_json))]
    for move in pairs:
        if game.is_solved(states[-1]):
            raise ValueError("the link has moves after the end of the game")
        states.append(game.apply_move(states[-1], move))
    return {
        "moves": pairs,
        "states": [state.to_dict() for state in states],
        "view": _view(states[-1]),
    }


# --------------------------------------------------------------------------- #
# Bots                                                                         #
# --------------------------------------------------------------------------- #

def _describe(value: object) -> str:
    """Return ``repr(value)``, short, and safe even if the bot broke it."""
    try:
        text = repr(value)
    except Exception:
        text = f"<{type(value).__name__}>"
    return text if len(text) <= _MAX_DETAIL else text[:_MAX_DETAIL] + "..."


def _failure(result: str, detail: str) -> JsonDict:
    return {"result": result, "detail": detail}


def _late(result: str, what: str, spent_ms: float, limit_ms: float | None) -> JsonDict | None:
    """Return the failure of passing a time limit, or ``None``."""
    if limit_ms is None or spent_ms <= limit_ms:
        return None
    return _failure(result, f"{what} took {spent_ms:.0f} ms; the limit is {limit_ms:g} ms")


@_as_json
def start_bot(name: str, seed: int) -> JsonDict:
    """Build a new instance of a player for one game, as the evaluation does.

    Returns:
        ``{"elapsed_ms", "failure"}``. ``failure`` is ``None``, or the
        ``{"result", "detail"}`` that ends the game.
    """
    global _BOT
    _BOT = None
    cls = _player_class(name)
    since = time.perf_counter()
    failure: JsonDict | None = None
    try:
        player = cls.create(seed=seed)
    except (Exception, SystemExit) as exc:
        failure = _failure(BUILD_ERROR, f"create() raised {_describe(exc)}")
    elapsed = (time.perf_counter() - since) * _MS_PER_SECOND
    failure = failure or _late(BUILD_TIMEOUT, "create()", elapsed, LIMITS.build_ms)
    if failure is None:
        _BOT = _BotGame(player, elapsed)
    return {"elapsed_ms": elapsed, "failure": failure}


@_as_json
def bot_move(state_json: str) -> JsonDict:
    """Ask the bot built by :func:`start_bot` for a move, and play it.

    Returns:
        ``{"elapsed_ms", "failure", "move", "view"}``. The last two are ``None`` if
        the bot failed.
    """
    if _BOT is None:
        raise RuntimeError("webglue.start_bot(name, seed) must be called before bot_move")
    state = _read(state_json)
    answer: JsonDict = {"failure": None, "move": None, "view": None}
    move: Any = None
    since = time.perf_counter()
    try:
        # A copy, so that not even a bot that bypasses immutability can change
        # the real game.
        move = _BOT.player.choose_move(replace(state))
    except (Exception, SystemExit) as exc:
        answer["failure"] = _failure(ERROR, f"choose_move() raised {_describe(exc)}")
    elapsed = (time.perf_counter() - since) * _MS_PER_SECOND
    _BOT.spent_ms += elapsed
    answer["elapsed_ms"] = elapsed
    answer["failure"] = (
        answer["failure"]
        or _late(MOVE_TIMEOUT, "a move", elapsed, LIMITS.move_ms)
        or _late(TOTAL_TIMEOUT, "the game", _BOT.spent_ms, LIMITS.total_ms)
    )
    if answer["failure"] is None and not game.is_legal(state, move):
        answer["failure"] = _failure(ILLEGAL_MOVE, f"illegal move {_describe(move)}")
    if answer["failure"] is None:
        clean = (int(move[0]), int(move[1]))
        answer.update(move=clean, view=_view(game.apply_move(state, clean)))
    return answer
