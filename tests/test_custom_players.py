"""Contract tests for the submitted players in ``players/custom/``.

Discovery is automatic: this module loads the manifests and checks every player
that ``players/custom/players.yaml`` admits. There is nothing to edit here.

These tests live outside the main suite. ``tests.yml`` skips this file and the
Custom players workflow runs it alone, so a broken submission fails its own check
and not every other pull request.

A submitted player must:

* have a name that no other player uses, submitted **or built-in**;
* declare who it is, and be built from a seed;
* play every level without crashing, hanging or making an illegal move;
* be its own work: it may not import the solver or another player.
"""

from __future__ import annotations

import ast
import inspect
from pathlib import Path

import pytest

from hanoiarena.evaluation import FAILURES, Limits, play_game
from hanoiarena.levels import LEVELS, create_state
from hanoiarena.manifest import BUILTIN, BUILTIN_MANIFEST, CUSTOM, CUSTOM_MANIFEST, load_players
from hanoiarena.player import Player
from hanoiarena.registry import Registry

#: More than one, because a player may configure itself from the seed.
SEEDS = (0, 1)

#: More generous than the evaluation: what is tested here is "does not crash or
#: hang", not "is fast enough".
LIMITS = Limits(move_ms=5_000, build_ms=5_000, total_ms=60_000)

#: Modules a submission may not import. The solver knows the answer, and the
#: other players are somebody else's work.
FORBIDDEN = ("hanoiarena.solver", "hanoiarena.evaluation", "players")


def _load() -> tuple[Registry, Exception | None]:
    """Load both manifests, so that a clash with a built-in name is an error too."""
    registry = Registry()
    try:
        load_players(
            {BUILTIN: BUILTIN_MANIFEST, CUSTOM: CUSTOM_MANIFEST}, registry=registry, strict=True
        )
    except Exception as exc:  # reported by test_the_manifests_load
        return registry, exc
    return registry, None


_REGISTRY, _ERROR = _load()
CUSTOM_NAMES = [name for name in _REGISTRY.names() if _REGISTRY.origin(name) == CUSTOM]


def _kind(name: str) -> type[Player]:
    return type(_REGISTRY.get(name))


def forbidden_imports(source: str) -> list[str]:
    """Return the names imported by ``source`` that a submission may not use."""
    found: list[str] = []
    for node in ast.walk(ast.parse(source)):
        names: list[str] = []
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [f"{node.module or ''}.{alias.name}" for alias in node.names]
        found += [
            name for name in names
            if any(name == bad or name.startswith(f"{bad}.") for bad in FORBIDDEN)
        ]
    return found


def test_the_manifests_load():
    """Every submission imports, is built, declares who it is and has a unique name."""
    assert _ERROR is None, f"players/custom/players.yaml is not valid: {_ERROR}"


@pytest.mark.parametrize("source", [
    "import hanoiarena.solver", "from hanoiarena import solver", "from hanoiarena.solver import x",
    "from players.builtin.recursive import Recursive", "import players.custom.other",
])
def test_the_import_check_finds_forbidden_modules(source):
    assert forbidden_imports(source)


def test_the_import_check_accepts_the_public_api():
    assert not forbidden_imports("import heapq\nfrom hanoiarena.game import State\nfrom hanoiarena import game")


@pytest.mark.parametrize("name", CUSTOM_NAMES)
def test_is_its_own_work(name):
    path = Path(inspect.getfile(_kind(name)))
    assert not forbidden_imports(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", CUSTOM_NAMES)
def test_create_accepts_a_seed(name):
    for seed in SEEDS:
        assert isinstance(_kind(name).create(seed=seed), _kind(name))


@pytest.mark.parametrize("level", LEVELS, ids=lambda level: level.name)
@pytest.mark.parametrize("name", CUSTOM_NAMES)
def test_plays_every_level_without_failing(name, level):
    """Not solving a game is allowed; crashing, hanging or cheating is not."""
    for seed in SEEDS:
        result = play_game(_kind(name), create_state(level, seed), seed=seed, limits=LIMITS)
        assert result.result not in FAILURES, f"seed {seed}: {result.result}: {result.detail}"
