"""Hanoi Arena — a Towers of Hanoi engine, a clean player API, reference players,
and an automatic evaluation of every player.

The same code runs the evaluation (in CI) and live play in the browser (via
Pyodide). One source of truth.

Public surface:

* :mod:`hanoiarena.game` — pure game rules (``State``, ``legal_moves``, ``apply_move``, ...).
* :mod:`hanoiarena.levels` — difficulty levels and starting states.
* :class:`hanoiarena.player.Player` — the interface every bot implements.
* :func:`hanoiarena.evaluation.play_game` — one bot plays one game, under time limits.
* :func:`hanoiarena.evaluation.run_evaluation` — every bot plays every ranked level.
* :class:`hanoiarena.registry.Registry` — the catalogue of players.
* :func:`hanoiarena.manifest.load_players` — populate the registry from the
  ``players/builtin`` and ``players/custom`` manifests.
"""

from __future__ import annotations

from . import game, levels
from .game import Move, State
from .player import Player
from .registry import REGISTRY, Registry

__all__ = ["game", "levels", "Move", "State", "Player", "Registry", "REGISTRY", "__version__"]
__version__ = "0.1.0"
