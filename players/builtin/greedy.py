"""The `greedy` player: a naive heuristic that looks one move ahead.

It works in small games and wastes many moves in large ones. It never plans.
"""

from __future__ import annotations

from collections import Counter

from hanoiarena.game import Move, Pegs, State, apply_move, legal_moves
from hanoiarena.player import Player


class Greedy(Player):
    """Goes to the least visited position, and among those to the best looking one."""

    def __init__(self) -> None:
        self._visits: Counter[Pegs] = Counter()

    @classmethod
    def get_name(cls) -> str:
        return "greedy"

    @classmethod
    def get_authors(cls) -> list[str]:
        return ["builtin"]

    @classmethod
    def get_icon(cls) -> str:
        return "🐿️"

    @classmethod
    def get_description(cls) -> str:
        return (
            "Looks one move ahead. Avoids positions it has already visited and "
            "prefers those with large discs on the target peg."
        )

    def choose_move(self, state: State) -> Move:
        self._visits[state.pegs] += 1

        def badness(move: Move) -> tuple[int, int]:
            after = apply_move(state, move)
            misplaced = sum(
                2**disc
                for index, peg in enumerate(after.pegs)
                if index != after.target
                for disc in peg
            )
            return (self._visits[after.pegs], misplaced)

        return min(legal_moves(state), key=badness)
