"""The `random` player: the baseline. The simplest complete example of a bot."""

from __future__ import annotations

import random

from hanoiarena.game import Move, State, legal_moves
from hanoiarena.player import Player


class Random(Player):
    """Picks a legal move uniformly at random."""

    def __init__(self, seed: int = 0) -> None:
        # A private generator: repeatable, and it does not touch global state.
        self._rng = random.Random(seed)

    @classmethod
    def create(cls, seed: int) -> Random:
        return cls(seed)

    @classmethod
    def get_name(cls) -> str:
        return "random"

    @classmethod
    def get_authors(cls) -> list[str]:
        return ["builtin"]

    @classmethod
    def get_icon(cls) -> str:
        return "🎲"

    @classmethod
    def get_description(cls) -> str:
        return "Picks any legal move at random. The baseline every other player has to beat."

    def choose_move(self, state: State) -> Move:
        return self._rng.choice(legal_moves(state))
