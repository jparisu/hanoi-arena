"""Player registry — the in-memory catalogue of available players.

The registry is a simple ``name -> Player`` dictionary. It is populated by
:mod:`hanoiarena.manifest`, which reads the human-edited manifests. The
evaluation and the web page both iterate over the registry; **neither ever
hard-codes player names**.

The registry is intentionally dumb: discovery (who gets admitted) lives in the
manifest so that the trust boundary is visible in a single PR diff. The one extra
thing it records is each player's **origin** — the label of the manifest that
admitted it, ``"builtin"`` or ``"custom"``. That is a fact about the admission,
and the scoreboard shows it, which would otherwise mean re-reading the YAML.
"""

from __future__ import annotations

from .player import Player


class Registry:
    """A mapping of unique player name -> :class:`~hanoiarena.player.Player`."""

    def __init__(self) -> None:
        self._players: dict[str, Player] = {}
        self._origins: dict[str, str] = {}

    def register(self, player: Player, *, replace: bool = False, origin: str = "") -> None:
        """Add ``player`` to the registry.

        Args:
            player: an instance of a :class:`~hanoiarena.player.Player` subclass.
            replace: if ``False`` (default), registering a name that already
                exists raises. Set ``True`` to overwrite.
            origin: label of the manifest that admitted this player, e.g.
                :data:`~hanoiarena.manifest.BUILTIN`. Empty when unknown.

        Raises:
            TypeError: if ``player`` is not a :class:`Player`.
            ValueError: if the name is already taken, ignoring case, and
                ``replace`` is False.
        """
        if not isinstance(player, Player):
            raise TypeError(f"{player!r} is not a Player instance")
        name = player.name
        if not replace:
            taken = {other.strip().casefold(): other for other in self._players}
            clash = taken.get(name.strip().casefold())
            if clash is not None:
                where = f" (from {self._origins[clash]})" if self._origins[clash] else ""
                raise ValueError(f"A player named {clash!r} is already registered{where}")
        self._players[name] = player
        self._origins[name] = origin

    def get(self, name: str) -> Player:
        """Return the registered player named ``name`` (raises ``KeyError``)."""
        return self._players[name]

    def names(self) -> list[str]:
        """Return the registered player names, in insertion order."""
        return list(self._players)

    def all(self) -> list[Player]:
        """Return all registered player instances, in insertion order."""
        return list(self._players.values())

    def origin(self, name: str) -> str:
        """Return the label of the manifest that admitted ``name`` (``""`` if none)."""
        return self._origins.get(name, "")

    def clear(self) -> None:
        """Remove every registered player."""
        self._players.clear()
        self._origins.clear()

    def __len__(self) -> int:
        return len(self._players)

    def __contains__(self, name: object) -> bool:
        return name in self._players


#: The default, process-wide registry used by the evaluation and the web page.
REGISTRY = Registry()
