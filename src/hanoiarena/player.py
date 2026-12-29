"""The player API — the spine of the whole project.

Everything (the evaluation, the web page, and every externally submitted bot)
depends on this one small interface. A player declares **who it is** and
implements **one method**, :meth:`Player.choose_move`.

Keeping the move contract tiny is a feature: every extra parameter is one more
thing an outsider can get wrong. The state already carries all the information
about the game. Time limits belong to the *caller*, so they live in the evaluation.

There are two other things a player must provide, and both exist because the
*caller* needs them, not because the bot does:

**Identity.** :meth:`~Player.get_name`, :meth:`~Player.get_authors` and
:meth:`~Player.get_description` are ``classmethod``\\ s, so the evaluation, the
docs and the web app can all read a player's identity **without constructing
it**. They are abstract, which means :class:`abc.ABCMeta` refuses to instantiate
a subclass that has not filled them in::

    TypeError: Can't instantiate abstract class MyBot without an implementation
               for abstract method 'get_name'

**Construction.** :meth:`~Player.create` is the *only* way the evaluation builds
a player, and it receives only a ``seed``. A bot is free to ignore the seed (a
deterministic bot has nothing to seed), but every bot is offered one, so repeated
games can differ. Because ``create`` is a classmethod, a bot may also use the
seed to vary its own configuration.

Why a factory rather than a ``seed`` parameter on every ``__init__``: it keeps a
caller's concern out of the signature every author has to write, and it gives
the caller one uniform construction path instead of inspecting signatures to see
which bots accept what.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .game import Move, State


class Player(ABC):
    """A Hanoi player. Implement the four accessors, then :meth:`choose_move`.

    A player must be able to play **every** level: 3 or 4 pegs, any number of
    discs, and any start.
    """

    # ----------------------------------------------------------------- #
    # Identity — readable without constructing the player               #
    # ----------------------------------------------------------------- #

    @classmethod
    @abstractmethod
    def get_name(cls) -> str:
        """Return this player's unique, human-readable name.

        Shown in the scoreboard, the web app and the docs. Must be unique across
        every player, built-in or submitted, ignoring case. CI rejects duplicates.
        """

    @classmethod
    @abstractmethod
    def get_authors(cls) -> list[str]:
        """Return the author(s) of this player, as a non-empty list of names."""

    @classmethod
    @abstractmethod
    def get_description(cls) -> str:
        """Return a one-or-two-sentence description of how this player decides.

        This is what the scoreboard and the docs show next to the name, so
        describe the *strategy*, not the implementation.
        """

    @classmethod
    @abstractmethod
    def get_icon(cls) -> str:
        """Return a single emoji shown beside this player's name.

        Emoji rather than an image because it needs to work in three places that
        cannot all render markup: the scoreboard, a native ``<select>`` option in
        the web app (which renders text only), and plain-text docs. Keep it to one
        glyph — two-glyph sequences break table alignment.
        """

    # ----------------------------------------------------------------- #
    # Construction — the evaluation's only entry point                  #
    # ----------------------------------------------------------------- #

    @classmethod
    def create(cls, seed: int) -> Player:
        """Build an instance of this player for one game.

        The default implementation ignores ``seed`` and calls ``cls()``. Override
        it if your player takes constructor arguments, or if you want the seed to
        influence how it is configured.

        Args:
            seed: a reproducible seed for this game. Never ``None``.

        Returns:
            A ready-to-play instance.
        """
        return cls()

    # ----------------------------------------------------------------- #
    # Playing                                                           #
    # ----------------------------------------------------------------- #

    @abstractmethod
    def choose_move(self, state: State) -> Move:
        """Choose the next move.

        The same instance plays the whole game, so a player may plan once and
        remember its plan.

        Args:
            state: everything about the game: discs, target peg, cost paid and
                moves made. It is immutable.

        Returns:
            ``(from_peg, to_peg)``. It **must** be legal: an illegal move ends
            the game unsolved.
        """

    @property
    def name(self) -> str:
        """The name of this player; the same as :meth:`get_name`."""
        return self.get_name()

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"<{type(self).__name__} name={self.name!r}>"
