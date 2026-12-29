"""Drive the web app headlessly, via Node, with the real Python bridge behind it.

The Python suite cannot see the browser layer, and that blind spot is where "the
button does nothing" comes from. ``tests/js/boot_test.js`` boots the shipped
scripts against a small DOM and plays whole games by clicking.

Nothing about the game is simulated there: every call reaches ``web/webglue.py``
through a pipe answered here. Only the download of Pyodide is left out.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
import time
from pathlib import Path

import pytest
import webglue
from players.builtin.recursive import Recursive

from hanoiarena.evaluation import Limits, run_evaluation
from hanoiarena.manifest import load_players
from hanoiarena.registry import Registry

ROOT = Path(__file__).resolve().parent.parent
BOOT_TEST = ROOT / "tests" / "js" / "boot_test.js"
#: The whole script takes a few seconds; a hang must not block the suite.
TIMEOUT_S = 60


class Hostile(Recursive):
    """Plays well, but every text it provides tries to be HTML."""

    @classmethod
    def get_name(cls):
        return "<img src=x onerror=alert(1)>"

    @classmethod
    def get_authors(cls):
        return ["<img src=x>"]

    @classmethod
    def get_description(cls):
        return "<img src=x>"


class Crash(Recursive):
    @classmethod
    def get_name(cls):
        return "crash"

    def choose_move(self, state):
        raise RuntimeError("kaboom")


class Cheat(Recursive):
    @classmethod
    def get_name(cls):
        return "cheat"

    def choose_move(self, state):
        return (0, 9)


class Slow(Recursive):
    @classmethod
    def get_name(cls):
        return "slow"

    def choose_move(self, state):
        time.sleep(0.3)
        return super().choose_move(state)


class NoStart(Recursive):
    @classmethod
    def get_name(cls):
        return "nostart"

    def __init__(self) -> None:
        raise RuntimeError("no engine")


class Circles(Recursive):
    """Moves the smallest disc between two pegs forever."""

    @classmethod
    def get_name(cls):
        return "circles"

    def choose_move(self, state):
        return (0, 1) if 1 in state.pegs[0] else (1, 0)


@pytest.fixture
def stub_players(monkeypatch):
    """Make the page offer the built-in players and every stub above."""
    registry = load_players(registry=Registry())
    for cls in (Hostile, Crash, Cheat, Slow, NoStart, Circles):
        # NoStart cannot be built, which is the point: register it unbuilt.
        registry.register(object.__new__(cls))
    monkeypatch.setattr(webglue, "load_players", lambda *args, **kwargs: registry)
    monkeypatch.setattr(webglue, "LIMITS", Limits(move_ms=200))
    return registry


@pytest.mark.skipif(
    shutil.which("node") is None and not os.environ.get("CI"), reason="node is not installed"
)
def test_web_app(stub_players):
    shown = Registry()
    for name in ("random", "recursive", "crash", Hostile.get_name()):
        shown.register(stub_players.get(name))
    leaderboard = run_evaluation(shown, games=2, use_subprocess=False)

    process = subprocess.Popen(
        ["node", str(BOOT_TEST)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        cwd=ROOT,
        env={**os.environ, "LEADERBOARD": json.dumps(leaderboard)},
    )
    watchdog = threading.Timer(TIMEOUT_S, process.kill)
    watchdog.start()
    try:
        assert process.stdin is not None and process.stdout is not None
        for line in process.stdout:
            name, args = json.loads(line)
            try:
                answer = {"value": getattr(webglue, name)(*args)}
            except Exception as exc:
                answer = {"raised": repr(exc)}
            process.stdin.write(json.dumps(answer) + "\n")
            process.stdin.flush()
        code = process.wait()
    finally:
        watchdog.cancel()
        process.kill()
    # The script writes one line per check to stderr, which pytest shows on failure.
    assert code == 0, "the web app failed; see the checks marked FAIL in the captured stderr"
