"""The `recursive` player: the textbook solution, from any position.

It is perfect with 3 pegs. With 4 pegs it still solves the game,
but it uses the extra peg only when a disc happens to be there, so it pays far
more than needed. Beating it with 4 pegs is the open challenge.
"""

from __future__ import annotations

from hanoiarena.game import Move, State
from hanoiarena.player import Player


class Recursive(Player):
    """Places discs from largest to smallest, as if there were only 3 pegs."""

    @classmethod
    def get_name(cls) -> str:
        return "recursive"

    @classmethod
    def get_authors(cls) -> list[str]:
        return ["builtin"]

    @classmethod
    def get_icon(cls) -> str:
        return "🪆"

    @classmethod
    def get_description(cls) -> str:
        return (
            "The textbook recursion: to move a disc, first gather the smaller ones "
            "on a spare peg. Perfect with 3 pegs, wasteful with 4."
        )

    def choose_move(self, state: State) -> Move:
        where = {disc: index for index, peg in enumerate(state.pegs) for disc in peg}
        goal = state.target
        move: Move | None = None
        for disc in range(state.discs, 0, -1):
            if where[disc] != goal:
                # This disc must reach `goal`, so the smaller ones go elsewhere.
                move = (where[disc], goal)
                goal = next(p for p in range(len(state.pegs)) if p not in move)
        if move is None:
            raise ValueError("the game is already solved")
        return move
