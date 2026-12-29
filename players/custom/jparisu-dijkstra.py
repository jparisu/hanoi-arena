"""The `dijkstra` player: finds the cheapest solution with Dijkstra's algorithm."""

from __future__ import annotations

from heapq import heappush, heappop

from hanoiarena.game import Move, State, Pegs
from hanoiarena.game import legal_moves, move_cost, apply_move, is_solved
from hanoiarena.player import Player


class Dijkstra(Player):
    """Searches for the cheapest solution and follows it."""

    def __init__(self) -> None:
        super().__init__()

        # Store the path
        self._path : dict[Pegs, Move] = {}

    @classmethod
    def get_name(cls) -> str:
        return "dijkstra"

    @classmethod
    def get_authors(cls) -> list[str]:
        return ["jparisu"]

    @classmethod
    def get_icon(cls) -> str:
        return "🧭"

    @classmethod
    def get_description(cls) -> str:
        return "Explores positions with Dijkstra's algorithm until it reaches the solution."

    def choose_move(self, state: State) -> Move:
        if not self._path or not state.pegs in self._path:
            self._path = self._reckon_dijkstra(state)
        return self._path[state.pegs]

    def _reckon_dijkstra(self, state: State) -> dict[Pegs,Move]:
        # Dijkstra's algorithm.

        queue : list[tuple[int, Pegs, tuple[Move,Pegs]]] = []  # store the nodes to visit
        visited : dict[Pegs, tuple[Move,Pegs]] = {}  # store the visited nodes

        queue.append((0, state.pegs, (None,None)))

        while len(queue) != 0:

            # Closest node to the origin
            g, current_pegs, previous = heappop(queue)
            current_state = Dijkstra.__state_from_pegs(current_pegs, state)

            # Check if already visited
            if current_pegs in visited:
                continue
            else:
                visited[current_pegs] = previous

            # Solve the inverse path
            if is_solved(current_state):

                path : dict[Pegs,Move] = {}  # Store

                prev_move = previous[0]
                prev_pegs = previous[1]

                while prev_move != None:
                    path[prev_pegs] = prev_move
                    prev_move, prev_pegs = visited[prev_pegs]

                return path

            # Add neighbors
            for move in legal_moves(current_state):
                next_state = apply_move(current_state, move)
                next_pegs = next_state.pegs
                cost = move_cost(current_state, move)

                if next_pegs not in visited:
                    heappush(queue, (g+cost, next_pegs, (move, current_pegs)))


        raise ValueError("Not solution to this graph")


    @staticmethod
    def __state_from_pegs(pegs: Pegs, state: State) -> State:
        return State(pegs=pegs, target=state.target)
