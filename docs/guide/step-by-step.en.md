# Step-by-step guide

The project is about building a **one-player turn-based game**: the rules as a
Python library, several difficulty levels, an interface for other people's bots
to plug into, bots of your own, a page where anyone can play, and an evaluation
that scores every bot and publishes the result.
This guide puts that work in order, as a list of tasks.

The work is split into seven steps, numbered 0 to 6, and each step into several
tasks, from **T0.1** to **T6.3**. Each task builds on the one before it, so
skipping one forces you back to it later with more code on top.

## How to use it

Each task describes what has to be done by that point.
Deciding *how* to do it is part of the exercise, and the technique you need is
explained in the section of the [Guide](index.md) that each task links to.

Every task ends in an observable result —a URL that opens, a command that
answers, a test that passes— marked in a green box. Until that result can be
demonstrated, the task is still open.

Under the title of each task is the **requirement** of the assignment it
contributes to, numbered 1.1 to 5.3. They are two different numberings: **T1.2**
is a task of this guide and **1.2** is a requirement of the assignment. The table
[Which page helps with each requirement](index.md#which-page-helps-with-each-requirement)
goes the other way round.

!!! note "The assignment has the last word"
    This guide proposes one path, not the only one. What is assessed are the
    requirements of the assignment published on Canvas; if the two texts disagree,
    the assignment is right.

!!! warning "Towers of Hanoi is the example, not the template"
    Each task points out how this repository solves it. Use it to see one possible
    solution, not to copy the structure: the team has to understand and defend its
    own. Besides, **you cannot choose Hanoi**. It is too simple: with 3 pegs it has
    a known exact solution, and two of its three levels always start the same way,
    while in your game every game must be different.

---

## The whole path

```mermaid
flowchart LR
    S0["0 · The repository"] --> S1["1 · The game"]
    S1 --> S2["2 · The platform"]
    S2 --> S3["3 · The bots"]
    S3 --> S4["4 · The web"]
    S4 --> S5["5 · The evaluation"]
    S5 --> S6["6 · Shipping it"]
```

| Step | What you build | When it ends, you have | Main requirements |
|---|---|---|---|
| **0** | the repository | an empty project that is public, installable, protected and documented | 5.1, 5.2, 5.3 |
| **1** | the rules and the levels | a correct game, playable from a Python prompt | 1.1 |
| **2** | the `Player` interface | a platform someone from outside can plug a bot into | 2.1, 2.2, 2.3 |
| **3** | the bots | a bot that plays well, with measured results, and another one in another team's game | 3.1, 3.2, 3.3 |
| **4** | the web page | a public URL where anyone can play | 1.2, 1.3 |
| **5** | the evaluation | a ranking that publishes itself | 4.1, 4.2 |
| **6** | shipping it | a project somebody else can use and the team can explain | all |

---

## Index

[TOC]

---

## Three rules, before you start

These three rules apply from Step 1 to the end of the project. They are how any
team that shares a repository works.

**1. Everything arrives by pull request. Nobody writes to `main` directly.**
Every change lives on a branch first and reaches `main` through a pull request
that somebody else approves. `main` is the version that works, the one that gets
deployed and the one an outsider sees, so it should never hold half-finished
work. The only exception is Step 0, where there is nothing to protect yet.

**2. Nothing is merged without review, without tests and without documentation.**
A pull request is ready when somebody else has read and approved it, when the
automatic checks are green, and when the documentation reflects what the change
does. Reviewing is not distrusting your teammate: it is the cheapest way to find
bugs, and the only way for the whole team to know the whole codebase.

**3. Every step ends in a stable state.**
When a step closes, the project has to be whole: the tests pass, the
documentation is published, and what used to work still works. A step that
leaves the repository half-done turns the next one into a repair job, and the
problem drags on to the end.

---

## Step 0 — The repository

The repository is where the project lives, and it gets configured before a
single line of game exists: public, installable, protected, with automatic tests
and with a published documentation site.

It is the only step worked on directly against `main`. From Step 1 onwards,
every change arrives by pull request.

---

### 📌 **T0.1 — The repository**

**Requirement:** 5.1

The repository is created **public** on GitHub, with a short, descriptive name,
and with the three files GitHub offers when you create it: a `README`, a
`.gitignore` for Python and a license. Teammates are invited as collaborators
from the very first moment.

The license is the part most people skip and the one with the most
consequences. A public repository with no license is not open source, because
copyright applies by default and nobody may legally reuse the code. The
recommended license is **MIT**, unless the team has a specific reason to choose
another.

**References.** [First steps](github/first-steps.md) ·
[Choosing a license](github/first-steps.md#choosing-a-license)

!!! check "Result"
    A public repository URL exists, and teammates can clone it and push a
    branch.

---

### 📌 **T0.2 — The installable package**

**Requirement:** 1.1

The project stops being a folder of scripts and becomes an installable Python
package. That means a `pyproject.toml` file describing it and the code placed
under `src/yourgame/`, then installed in editable mode inside a virtual
environment.

The `src/` layout is not decoration. It stops Python from importing the source
folder by accident, so the tests run against the package exactly as whoever
installs it receives it, and not against the loose files in the working
directory. From here on, everything that comes next —the tests, the web app, the
evaluation and somebody else's bot— can import the game with a single line.

**References.** [What is a library](python-library/library.md) ·
[Organization](python-library/organization.md#the-src-layout) ·
[Installation and usage](python-library/installation-and-usage.md)

!!! check "Result"
    The statement `import yourgame` works from any directory on the system, not
    just from the project folder.

---

### 📌 **T0.3 — The workflow**

**Requirement:** 5.2

The `main` branch is protected in the repository settings: it starts requiring a
pull request and at least one approving review, and stops accepting direct
pushes. The repository also gets a pull request template, so that every change
answers the same questions: what the change does, and whether the tests and the
documentation have been updated.

It is worth doing while the repository is empty and the rule bothers nobody.
Applying it halfway through the project means undoing weeks of habits already
formed, and by then the protection feels like an obstacle instead of the normal
way to work.

**References.**
[Repository configuration](github/repository-configuration.md) ·
[Pull requests](github/pull-requests.md#pull-request-templates)

!!! check "Result"
    An attempt to `git push origin main` is rejected, and a pull request states
    clearly that it needs an approving review before it can be merged.

---

### 📌 **T0.4 — The automatic checks**

**Requirement:** 5.3

The repository gets a GitHub Actions workflow, defined in
`.github/workflows/tests.yml`, that on every change installs the package and
runs the tests with `pytest` alongside a style checker. That workflow is then
declared as a **required status check** in the rules for the `main` branch.

There is nothing worth testing yet, so a single test checking that the package
imports correctly is enough. What this task builds is the mechanism, not the
coverage. Once it is declared required, a red test suite stops being a warning
somebody has to remember to look at and becomes a blocked merge button.

**References.** [GitHub Actions](github/actions.md#running-the-tests) ·
[Required status checks](github/repository-configuration.md#required-status-checks)

!!! check "Result"
    A pull request shows a green check, and a deliberately broken test turns it
    red and prevents the change from being merged.

---

### 📌 **T0.5 — The documentation site**

**Requirement:** 2.3

The project publishes a documentation site from the start. You need a
`mkdocs.yml` file, a `docs/index.md` with at least a paragraph inside it, the
repository imported into Read the Docs, and the build badge added to the
`README`.

Documentation is written better as the project advances, because every next step
already has somewhere to write down what it has just decided. The alternative is
leaving it for the end, and documentation written all at once in the final week
describes the project somebody remembers, not the one that exists.

**References.** [Documenting a project](documentation/documentation.md) ·
[MkDocs](documentation/mkdocs.md) ·
[Read the Docs](documentation/readthedocs.md)

!!! check "Result"
    A live documentation URL exists, with a page inside it, and it rebuilds
    automatically on every change.

!!! success "End of Step 0"
    An empty project that is already professional: public, installable,
    protected, tested on every change and documented at a real URL. Nothing
    works yet. Everything is ready for something to work.

---

## Step 1 — The game

The game starts from its rules, with no interface, no bots and no decoration.
When it ends there is a correct, complete game, with several levels, playable
from a Python interpreter.

---

### 📌 **T1.1 — The rules, before the code**

**Requirement:** 1.1

The game is described first in prose, on a page of `docs/`, for somebody who has
never heard of it. The description covers the starting position, what a turn
consists of, what makes a move legal, what the goal is, when the game ends —also
when it ends **without** being solved— and how it is scored.

Writing this page brings the game's ambiguities to the surface —*can you undo a
move?, what happens if there is no legal one left?, does every starting position
have a solution?*— at the moment when they still cost nothing. If they do not come
up here, they come up halfway through the web app, with three files already built
on top of the wrong answer.

If the game has **hidden information** or **chance**, the page says so
explicitly. Those two properties shape the design of everything that comes
afterwards, and they are decisions to take now rather than discover later.

**References.** [Documenting a project](documentation/documentation.md) ·
[Game rules](../game/rules.md)

!!! check "Result"
    A rules page exists that somebody outside the team could use to play a
    complete game on paper.

---

### 📌 **T1.2 — The state and the move**

**Requirement:** 1.1

The team decides which data fully describe one moment of the game, and what the
smallest piece of data is that describes a move. It is worth building them from
basic types —integers, tuples, strings— because those can be printed, compared,
copied and sent as JSON to a browser with very little extra work.

Three decisions deserve an explicit discussion:

- **What the state holds.** Everything a player needs in order to decide: the
  position, the goal, what has been spent and what is left. That way a bot receives
  one single object and nothing else.
- **What it leaves out.** What the player must not know: the squares not yet
  uncovered, the solution, the seed or the random events still to come. If the game
  has any of that, you need two different things, the full state and the **view**
  the player receives.
- **Whether it is immutable.** Here the recommended answer is yes: applying a move
  returns a new state instead of modifying the one it received. A bot that
  accidentally modifies the board it was handed produces a bug that is hard to
  track down.

In Hanoi nothing is hidden, so the full state is also what the bot sees. It is an
immutable class, and a move is a pair `(from_peg, to_peg)`:

```python
@dataclass(frozen=True)
class State:
    pegs: Pegs                    # the discs of each peg, from bottom to top
    target: int                   # the peg where the tower must end
    cost: int = 0                 # cost paid so far
    moves: int = 0                # moves made so far
```

**References.** [Organization](python-library/organization.md) ·
[`game.py`](https://github.com/jparisu/hanoi-arena/blob/main/src/hanoiarena/game.py)

!!! check "Result"
    A starting position can be written in a Python interpreter and printed to the
    screen.

---

### 📌 **T1.3 — The rules as pure functions**

**Requirement:** 1.1

The rules are implemented as a small set of functions. Almost any one-player
turn-based game stands on four, and these are the ones of Hanoi:

| Function | Answers |
|---|---|
| `legal_moves(state)` | which moves there are |
| `is_legal(state, move)` | whether this move can be made |
| `apply_move(state, move)` | which state comes next |
| `is_solved(state)` | whether the goal has been reached |

If your game can also be lost, add a fifth one, `is_over(state)`: it says whether the
game has ended, with the goal reached or not.

These functions must be **pure**: they do not print, do not read from standard
input, do not touch files and do not depend on any global state. If the game
involves chance, the random generator arrives as an argument. Everything else in
the project —the terminal loop, the bots, the web app and the evaluation— calls
these functions, and they can only agree with each other if there is a single place
where the rules live.

The boundary has to be strict: `apply_move` raises an exception when it receives
an illegal move, instead of silently doing something reasonable. That way a
bot's mistake fails immediately and at the place where it happened, instead of
corrupting the game and showing up three moves later.

**References.** [API](python-library/api.md) ·
[Code structure](../game/advanced/code-structure.md)

!!! check "Result"
    In a Python interpreter, applying a move to a position returns the next
    position, and the original position remains untouched.

---

### 📌 **T1.4 — The levels and the games**

**Requirement:** 1.1

The game offers **at least three difficulty levels**, and they differ in more than
their name: the size, the rules in force, the visible information or the random
events. A level is a set of parameters, not a copy of the code.

Every game must be different from the previous one, so you need a generator: from a
level and a **seed** it produces a starting position. The same seed always gives
the same game, and that is what lets you repeat a bug, write a test and put every
bot in front of the same games.

The generator has one more duty that is easy to forget: it must not produce
**impossible** games, nor games that are already solved. Many puzzles have starting
positions with no solution. The simplest way to avoid them is usually to start from
the solution and undo legal moves.

In Hanoi these are the levels, and `create_state(level, seed)` creates the game:

```python
LEVELS: tuple[Level, ...] = (
    Level("easy", pegs=3, discs=4),
    Level("medium", pegs=4, discs=6),
    Level("hard", pegs=4, discs=7, start=START_RANDOM),
)
```

**References.**
[`levels.py`](https://github.com/jparisu/hanoi-arena/blob/main/src/hanoiarena/levels.py)

!!! check "Result"
    Two different seeds of the same level give two different games, the same seed
    gives the same one twice, and all of them can be solved.

---

### 📌 **T1.5 — The score and the time**

**Requirement:** 1.1

Every game is evaluated on **two criteria**: the score and the time. They are kept
apart, because mixing them into a single number hides what happened: a slow bot
that plays well is not the same as a fast one that plays badly.

The **score** must allow games of different sizes to be compared, so it needs a
reference: the optimal solution if it can be computed, the best known one if not,
or a fixed value per level. You also have to decide what an unsolved game is worth.
In Hanoi the score is `100 * optimal / cost`, and 0 if the game is not solved.

The **time limit** applies to each move, **including the start of the game and the
first move**. It is a parameter and not a constant buried in the code: a person
needs a minute where a bot needs a second, and sometimes you want to remove it. It
belongs to whoever runs the game, not to the rules, which remain pure functions.

A one-player game needs something else. There is no opponent to end the game, and a
bot that walks in circles always meets the limit per move. A maximum number of
moves, or a total time per game, guarantees that every game ends. Hanoi uses both:

```python
@dataclass(frozen=True)
class Limits:
    move_ms: float | None = DEFAULT_MOVE_MS    # each move, the first one included
    build_ms: float | None = DEFAULT_BUILD_MS  # the start: building the player
    total_ms: float | None = DEFAULT_TOTAL_MS  # the whole game
```

**References.** [The evaluation](../game/advanced/evaluation.md)

!!! check "Result"
    The rules page explains how the score is computed, with an example, and how much
    time there is per move. The limit can be changed without touching the rules.

---

### 📌 **T1.6 — The tests for the rules**

**Requirements:** 1.1 and 5.3

The rules are tested in a `tests/test_game.py` file that mirrors the name of
`src/yourgame/game.py`. One code module corresponds to one test module, and that
correspondence makes it obvious at a glance when a test is missing.

The first things checked are the properties that hold in any game: the legal
moves of a hand-computed position, that `apply_move` does not modify its input,
that an illegal move raises an exception, that a solved position is detected as
such, and that a predefined sequence of moves ends with the expected score.

Then come the awkward cases, which is where the bugs concentrate: the smallest
possible board, the position with a single legal move or with none, the move at the
edge of the board, the game that uses up its moves, and everything that is not a
move, such as `None` or a tuple of three elements.

**References.** [Testing](python-library/testing.md)

!!! check "Result"
    The `pytest` command finishes green locally, and the automatic check shows
    green on the pull request.

---

### 📌 **T1.7 — A complete game from Python**

**Requirement:** 1.1

A short loop lets you play a whole game from the terminal: it asks for the level,
prints the state, reads a move from the keyboard, applies it and repeats until the
game ends, at which point it shows the score and the time. One person, one keyboard
and no graphical interface.

The loop puts everything above it to the test. If it turns out to be awkward to
write —because it forces you to reach into the internals of the structures, or
to keep a variable outside that should be part of the state, or to treat the
first turn as a special case— then the API is badly designed, and fixing it now
is far easier than doing it with a web app built on top.

The loop lives outside the library, as a script or as a small console entry
point. The package must remain importable and silent.

**References.**
[Installation and usage](python-library/installation-and-usage.md)

!!! check "Result"
    Somebody from the team plays a complete game of each level in a terminal, from
    start to finish.

!!! success "End of Step 1"
    Your game exists and is correct, with no interface at all. Anyone who
    installs your package can play from a Python prompt.

---

## Step 2 — The platform

The platform is the point where a bot plugs in, including one written by
somebody who has never seen the project's code.

---

### 📌 **T2.1 — The `Player` interface**

**Requirement:** 2.1

The platform defines an abstract base class with a single mandatory playing method,
`choose_move(self, state) -> Move`. The class also adds a class-level identity
—a name, the authors and a one-line description— and a factory
`create(cls, seed)`, so that a bot using randomness can be built
reproducibly.

The contract must be as small as the job allows. Every method the interface
demands is a method somebody from outside has to implement correctly, and
therefore one more way for their bot to arrive broken. A single method is
usually enough.

It is also worth stating **how long a player lives**. In Hanoi, the same instance
plays the whole game, so a bot can compute a plan on the first move and simply
follow it afterwards.

This is where the decision of task T1.2 about **what a player is allowed to see**
is applied. If there is no hidden information, it receives the whole state. If
there is, it receives a *view*, never the complete position. It is the one decision
in the project that cannot be added later without redoing whatever sits on top of
it.

**References.**
[Designing a plug-in API](python-library/api.md#designing-a-plug-in-api) ·
[Player API](../game/upload-a-bot/player-api.md)

!!! check "Result"
    An abstract class exists that refuses to be instantiated when a subclass
    does not implement `choose_move`.

---

### 📌 **T2.2 — The reference player**

**Requirement:** 2.1

The first implementation of the interface is a random player: it asks for the
legal moves, picks one at random with its own seeded generator, and returns it.

This player serves two purposes. It proves the interface is implementable, and
if writing the simplest possible bot turns out to be awkward, the interface gets
fixed now, while there is still only one implementation. And it works as a
measuring stick: every bot in the rest of the project is compared against the
random one, and doing better is the first meaningful achievement of any AI.

It is worth writing it the way somebody outside the team would, importing only
the public API. If the player needs a private helper function, that function is
part of the API and should be public.

**References.**
[`players/builtin/random.py`](https://github.com/jparisu/hanoi-arena/blob/main/players/builtin/random.py)

!!! check "Result"
    The random player plays a game until it ends, solved or not, without making a
    single illegal move.

---

### 📌 **T2.3 — The game runner**

**Requirement:** 2.1

One function, `play_game(player, state)`, is responsible for directing a complete
game: it builds the player, asks it for a move, checks it, applies it and repeats
the cycle until the game ends. When it finishes it returns how the game ended, the
cost or the points, the time of each move and the move history.

The runner validates **every** move before applying it, because it is the border
between the team's code and a stranger's. And it makes sure that a bot that
modifies what it receives only harms itself, with an immutable state or with a
copy.

It is also the one that measures the time and applies the limits of task T1.5.
Building the player counts: otherwise a bot can do all its computing in the
constructor without anyone measuring it.

The runner does not know *who* is playing. It knows an object that has a
`choose_move` method, and it knows nothing about strategies or rankings. That
ignorance is what makes it reusable without modification in Step 5.

**References.** [The evaluation](../game/advanced/evaluation.md)

!!! check "Result"
    A bot plays a game to the end, and the function returns the result, the score,
    the time and the list of moves.

---

### 📌 **T2.4 — The registry and unique names**

**Requirements:** 2.1 and 2.2

Bots are admitted in a single visible place: a list saying which file and which
class get in. The evaluation, the web page and the tests go through that list, and
none of them has the name of a bot written in its code. Adding a bot means adding
one file and one line.

The **name of each bot is unique**. It is what identifies the bot in the ranking,
and two bots with the same name mix their results or, worse, one replaces the other
without anyone noticing. The automatic check has to **fail** when a name is
repeated, both among the submitted bots and against the ones the project ships. A
warning in a log nobody reads is not enough.

**References.**
[Discovery: an explicit list](python-library/api.md#discovery-an-explicit-list-beats-a-folder-scan) ·
[`registry.py`](https://github.com/jparisu/hanoi-arena/blob/main/src/hanoiarena/registry.py)

!!! check "Result"
    A pull request with a bot named like one already admitted turns red, and the
    error message says which name is repeated.

---

### 📌 **T2.5 — The contract test**

**Requirement:** 2.2

One test goes through **every** submitted bot and makes it play every level, with
several seeds. It checks that the bots can be built, that they declare who they
are, that all their moves are legal and that they answer in time. The test is
generated from the registry, so that admitting a new bot requires writing no new
test.

Not solving a game is **not** a contract failure: a bad bot is valid and will get a
bad score. Crashing, hanging or cheating is.

That the test works is demonstrated by writing deliberately broken bots: one
that raises an exception, one that returns an illegal move, one that returns
nothing and one that never finishes. Each of them should fail cleanly and without
dragging the others down.

This test is what makes it safe to accept contributions from outside. Without
it, every bot received is a code review that has to be done perfectly by eye;
with it, a faulty pull request turns red on its own. In this repository it has its
own workflow, separate from the rest of the tests, and it is a
[required check](github/repository-configuration.md#required-status-checks).

**References.**
[Testing a contract other people implement](python-library/testing.md#testing-a-contract-other-people-implement) ·
[`test_custom_players.py`](https://github.com/jparisu/hanoi-arena/blob/main/tests/test_custom_players.py)

!!! check "Result"
    A deliberately broken bot fails in continuous integration, and a correct bot
    passes the checks without anyone having to write it a test of its own.

---

### 📌 **T2.6 — The documented API and the submission path**

**Requirement:** 2.3

The platform needs two documents, and they are documents of a different nature.
The **reference** is generated automatically from the docstrings with
`mkdocstrings`, so that a renamed parameter cannot leave an outdated page
behind.

The **tutorial** is written by hand and walks a person from nothing to a merged
bot: which file to copy, which method to implement, where to register it, which
command to run to check it and how to open the pull request. The steps are
numbered and the example file is shown whole, not as a loose fragment.

**References.**
[Documenting a project](documentation/documentation.md) ·
[API pages from docstrings](documentation/mkdocs.md#api-pages-from-docstrings) ·
[Submit a player](../game/upload-a-bot/submit-a-player.md)

!!! check "Result"
    Somebody outside the team follows the tutorial and opens a pull request that
    works, without needing to ask a single question.

!!! success "End of Step 2"
    Your game is a platform. Somebody from outside can add a bot to it without
    opening your code, and your tests will tell them if it is broken.

---

## Step 3 — The bots

The random player has existed since the previous step. Now you need bots that play
well, and measured results to prove it.

---

### 📌 **T3.1 — Doing better than the random player**

**Requirement:** 3.1

The first bot applies a practical rule about the game greedily: it scores every
legal move by how close it seems to leave the game to the goal, plays the
highest-scoring one and looks no further.

Such a bot soon trips over two problems typical of one-player games. It **walks in
circles**, because the best-scoring move is often undoing the previous one, so it
needs to remember where it has been. And it falls into **dead ends**, because many
games require moving away from the goal in order to reach it.

In Hanoi, the `greedy` bot gets 70 points on the easy level and less than 1 on the
other two. Even so, it is worth building before anything sophisticated, because it
provides a second measuring stick and because its scoring function is usually the
starting point for the heuristic of the next task.

**References.**
[`players/builtin/greedy.py`](https://github.com/jparisu/hanoi-arena/blob/main/players/builtin/greedy.py)

!!! check "Result"
    On the same games of the easy level, the greedy bot gets a clearly higher mean
    score than the random one.

---

### 📌 **T3.2 — Looking ahead**

**Requirement:** 3.1

The second bot plans. The algorithm depends on the game:

| The game is… | Starting point |
|---|---|
| deterministic, with everything in view | **A\*** or **IDA\***, with a heuristic |
| the same, but too large | beam search or weighted A\*, which give up on the optimum |
| about filling in while respecting constraints | backtracking with constraint propagation |
| one with chance or hidden information | **expectimax** or **Monte Carlo tree search** |

The piece that makes the difference is the **heuristic**, the estimate of what is
left until the end. If it never exceeds the real figure, A\* finds the best
solution; if it sometimes does, it may find a worse one, but much sooner. Choosing
between the two and being able to explain it is an important part of the exercise.

The time limit is not optional. An unbounded search takes minutes on a large
position, and the runner will count the game as lost. The bot watches its own clock
and returns the best it has before time runs out, or plans once and follows the
plan on the following moves.

!!! tip "Remember positions, not states"
    A search stores the positions it has already visited. If the state holds
    counters, such as the cost or the moves made, two states with the same board
    are not equal, and the search does not recognise that it has been there before.
    In Hanoi you have to remember `state.pegs`, not `state`.

!!! check "Result"
    The search bot does better than the greedy one on every level, and answers
    within the time limit on the hardest position the team can find.

---

### 📌 **T3.3 — Measuring the bots**

**Requirements:** 3.1 and 4.1

A command makes each bot play a batch of games and prints a table with its mean
score, how many it solved and its time per move. Every bot plays **exactly the same
games**, with the same seeds: if each one gets its own, the difference may be down
to luck.

The results are also looked at **by level**. A mean hides that a bot is perfect in
the small cases and does not finish the large ones.

"It seems better" is not a result; "it gets 57 out of 100 over 56 games, 100 with 3
pegs and less than 50 with 4" is, and it is the sentence that tells you whether the
last change achieved anything. It is, in fact, that of the `recursive` bot of this
repository:

```console
$ hanoi-evaluate --out results/leaderboard.json
Ranking (written to results/leaderboard.json):
  1. recursive            score  56.605   solved 56/56   failures 0   0.015 ms/move
  2. greedy               score  23.757   solved 56/56   failures 0   0.052 ms/move
  3. random               score   1.378   solved 56/56   failures 0   0.011 ms/move
```

!!! check "Result"
    A table with the score and the time of the random, greedy and search players
    exists, generated by a command that can be run again.

---

### 📌 **T3.4 — Explaining how it decides**

**Requirement:** 3.1

The bot gets its own documentation page: which heuristic it uses, which algorithm,
how much it searches and in which situations it plays badly. Being honest about the
weaknesses is more useful than praise, because a sentence like "with 4 pegs it does
not take advantage of the free peg" gives the reader something concrete to improve.

Writing it also prepares the oral defence. A bot whose strategy the team cannot
explain does not count, however good its results are.

**References.** [Documenting a project](documentation/documentation.md)

!!! check "Result"
    A page exists from which somebody outside the team could reimplement the
    bot.

---

### 📌 **T3.5 — A bot for another team's game**

**Requirement:** 3.2

The team chooses another team's game, follows its tutorial and sends it a bot by
pull request. The team writes the whole bot: no reusing other people's bots or
functions, and no changing a parameter of one that already exists. The assignment
explains what counts as a duplicated bot and how many can be sent.

The pull request follows the rules of the repository that receives it: its
template, its style and its checks. Before opening it, run locally the same tests
its continuous integration will run.

Whatever is missing from their documentation, tell them in an *issue*. It is the
same information you would like to receive yourselves.

**References.** [Pull requests](github/pull-requests.md) ·
[Submit a player](../game/upload-a-bot/submit-a-player.md)

!!! check "Result"
    A pull request exists in another team's repository, with green checks, and its
    link is written down for the final delivery.

---

### 📌 **T3.6 — Receiving another team's bot**

**Requirement:** 3.3

The link to the project is posted on the Canvas forum set up for it, so that other
teams can find it. When a pull request arrives, somebody from the team **reads it in
full** before merging it: it is somebody else's code, and it is going to run in your
continuous integration and in the browser of whoever visits the page.

The review checks what the tests cannot: that the bot does not read files or use the
network, that it does not copy another one, and that the change only touches what it
should. If something needs fixing, ask for it in the pull request itself.

**References.**
[Pull requests](github/pull-requests.md) ·
[Repository configuration](github/repository-configuration.md)

!!! check "Result"
    An external bot has been merged, with an approved review, and it appears in the
    ranking.

!!! success "End of Step 3"
    Your bot does better than the random and the greedy ones on every level, and you
    can explain why. Another team has a bot of yours, and you have one of theirs.

---

## Step 4 — Build and deploy

The game reaches somewhere anyone can play it. The chosen form is a **static
page**, served by [GitHub Pages](github/pages.md) from the repository itself,
just like [this project's page](https://jparisu.github.io/hanoi-arena). No server
is needed and there is no hosting cost, and the Python that is already written
runs directly in the browser thanks to
[Pyodide](web-app/static-web/pyodide.md).

!!! note "Streamlit is also a valid answer"
    If the team would rather not write any JavaScript,
    [Streamlit](web-app/streamlit/index.md) is an equally legitimate route. The
    rest of the step still applies and only the mechanics of tasks T4.1 to T4.3
    change. There are two differences to keep in mind: deployment happens on
    [Streamlit Community Cloud](web-app/streamlit/cloud.md) and not on Pages, so
    **the URL is different and lives on another service**, and a free app
    [sleeps when nobody is using it](web-app/streamlit/cloud.md#the-limits-that-will-bite-you).

    In either case, **the published URL goes in the `README.md`**, right at the
    top and as a link. Anyone visiting the repository has to be able to find the
    playable page without asking where it is.

---

### 📌 **T4.1 — A page served from the repository**

**Requirement:** 1.3

The repository gets a `web/` folder with three files —`index.html`, `style.css`
and `app.js`— that for now show nothing more than the name of the game. The
**Settings → Pages → Source** option is set to **GitHub Actions**, and the
project gets a deployment workflow that builds `web/` and publishes it.

This is done **before** there is anything to show. Getting the deployment
running while the page only says "hello" lets you make mistakes calmly and solve
the permissions problems without pressure; doing it the night before a demo,
with the game half finished, costs far more.

The page is tested locally by serving the folder with a server, never by
double-clicking the file. Under the `file://` protocol the browser blocks
`fetch()`, and a page that works locally but fails once published is almost
always explained by this.

**References.**
[Publishing a site of your own](github/pages.md#publishing-a-site-of-your-own) ·
[HTML, CSS and JavaScript](web-app/static-web/html-js.md)

!!! check "Result"
    A public `github.io` URL exists showing the provisional page, and it
    redeploys on every change to `main`. The link is in the `README`.

---

### 📌 **T4.2 — The game inside the browser**

**Requirement:** 1.2

A build script compresses `src/yourgame/` into a `web/py.zip` file, and the page
loads Pyodide, downloads that file, unpacks it and imports the package. Between
the Python and the page sits **a bridge module** that exposes exactly the
functions the page needs, and that exchanges JSON strings across the border
between Python and JavaScript.

The alternative, reimplementing the rules in JavaScript, produces two versions
of what took all of Step 1 to get right, and those two versions end up not
matching. There must be a single engine, used equally from the tests, the
evaluation and the page.

The `py.zip` file is generated output: the deployment workflow produces it and
it stays out of version control, because committing it to Git turns every
rebuild into a change to review.

**References.** [Python in the browser](web-app/static-web/pyodide.md) ·
[The web app](../game/advanced/web.md)

!!! check "Result"
    From the browser console you can ask the bridge for the legal moves of a
    position, and the answer comes from the project's Python.

---

### 📌 **T4.3 — The board and the click**

**Requirement:** 1.2

The page draws the board from the state, with one element per square, peg or
cell. Clicking those elements produces a move, which is applied through
the bridge and causes the page to redraw from the new state. The redraw always
starts from the state: modifying what is displayed directly and trusting it to
keep matching the game does not work.

All the drawing lives in a single function, called from every place the board
appears. Two copies of a board renderer start diverging within days.

**References.** [HTML, CSS and JavaScript](web-app/static-web/html-js.md)

!!! check "Result"
    A person can take a game from the start to the solution using only the browser.

---

### 📌 **T4.4 — A complete game**

**Requirement:** 1.2

The page gets what turns a board into a game: a selector with the **three levels**
or more, the cost or the points in view, a **time limit per move** that can be
changed or removed, and an ending that shows the score and the time. When time runs
out, something defined in the rules has to happen, not just a number turning red.

Everything this task needs already exists: the levels, the score and the limits
from Step 1, and a bridge able to call them. If the task requires writing new
game logic, that is a sign something has leaked into the wrong layer; the page
asks questions about the game, but it does not answer them.

Optionally, the page can let a bot play the game while the person watches, choosing
it from the list of registered players. It is the best way to understand what it
does well and what it does badly. If the game has hidden information, the page shows
only what the player may see, also when a bot is playing.

!!! check "Result"
    A person opens the URL, chooses a level and plays a complete game, including
    the ending with its score and its time.

---

### 📌 **T4.5 — Surviving whoever uses it**

**Requirements:** 1.2 and 1.3

The page is tested by trying to break it: making an illegal move, clicking an
element that is no longer there, double-clicking, letting the time run out, clicking
with the game already over, reloading mid-game and opening it on a phone. Each of
those actions should produce a clear message or produce nothing at all, but never a
blank page or a button that stops responding.

A static page has no server log, so an exception that escapes is invisible to
the team: whoever is using it sees a button that does nothing and has no way to
report what happened. That is why the page catches errors globally, displays
them somewhere visible, and wires each of its parts independently, so that a
failure in one does not silently dismantle the rest.

**References.**
[Failing loudly](web-app/static-web/html-js.md#failing-loudly)

!!! check "Result"
    The page does not break however much it is clicked, and a person with a
    phone and the link plays a complete game without anyone helping them.

!!! success "End of Step 4"
    A link you can send to anyone. They install nothing, and they play your game.

---

## Step 5 — The evaluation

The evaluation decides which bot is best. It runs automatically and publishes its
result where anyone can consult it.

---

### 📌 **T5.1 — The same games for everyone**

**Requirement:** 4.1

Every registered bot plays the same list of games: several levels, and several seeds
on each one. The games are played by reusing `play_game` from task T2.3 without
modifying it; if the need to write a second runner appears, it means the first one
knew too much about who was playing.

**Two criteria** are published for each bot: the mean score and the time per move.
The order of the ranking needs a written rule. In Hanoi only the score decides, and
two bots with the same one share the rank; the time is shown next to it. Using the
time as a tie-breaker is also reasonable, but the same bot takes a different time on
each machine and on each run.

The levels used to rank bots can be more than the ones offered to people. If every
bot solves everything, or none solves anything, the ranking does not tell them
apart.

The whole run is seeded from a single number, stored with the results, so that
anyone can repeat it and get the same scores. A ranking nobody can reproduce is a
ranking nobody trusts. Using another seed on each run, as this repository does,
prevents a bot from being tuned to a few specific games.

**References.** [The evaluation](../game/advanced/evaluation.md)

!!! check "Result"
    A command evaluates every bot and prints the complete ranking in the terminal,
    and two runs with the same seed give the same scores.

---

### 📌 **T5.2 — Surviving a bad player**

**Requirement:** 4.1

An evaluation runs unsupervised and with code written by other people inside it. The
failure that matters is not a bot playing badly, but a bot taking the whole run down
with it. Raising an exception, returning an illegal move, returning nothing,
never returning or taking too long to be built: each of those behaviours must cost
the offender the game in which it happens, and nothing more.

Almost everything is solved by catching exceptions and validating the move. The hard
case is the bot that **never finishes**: Python cannot stop a stuck function from
outside, so it has to run in another process, which is killed when time runs out.

This behaviour is demonstrated with tests and with deliberately broken bots: one
that fails, one that cheats, one that walks in circles and one that hangs. Each must
lose only its own games while the run reaches the end.

**References.** [Testing](python-library/testing.md) ·
[The evaluation](../game/advanced/evaluation.md)

!!! check "Result"
    A bot that raises an exception on every move finishes last with a recorded
    reason, and the evaluation still produces the complete table.

---

### 📌 **T5.3 — The ranking in a file**

**Requirement:** 4.1

The ranking is emitted as JSON in a file, and not only on standard output. The file
includes the time the run finished, the limits applied, the sorted ranking and the
metadata for each player that a page needs to draw the table without knowing
anything else.

The file is what makes the next two tasks possible: continuous integration stores
it, the web app reads it and anyone can check where a number comes from. None of that
is possible if the result only ever existed in a terminal that has since been closed.

It is **not** stored on the `main` branch. It is generated output, like `py.zip`, and
goes in `.gitignore`; the next task gives it a place of its own.

**References.** [The scoreboard](../game/advanced/scoreboard.md)

!!! check "Result"
    A `leaderboard.json` file exists that can be opened and read, and a command
    that regenerates it from scratch.

---

### 📌 **T5.4 — Automatic execution**

**Requirement:** 4.2

A workflow runs the evaluation every time a pull request is merged into `main`, as
well as once a week, and it also accepts a manual launch through
`workflow_dispatch`.

The result needs somewhere to be stored, and it cannot be `main`: it is protected,
and a workflow should not skip the rule the whole team follows. This repository's
solution is a **separate branch, `scores`**, which only contains the ranking. The
workflow writes there, nobody has to approve anything, and the history of `main`
keeps only the real changes.

There are two traps worth knowing about in advance:

- **A commit created by a workflow with its default token emits no `push` event.**
  The Pages deployment never finds out that a new ranking exists, so it must also
  listen for the evaluation workflow finishing, through `workflow_run`.
- **The bots are other people's code.** The job that runs them must not have write
  permission on the repository. One job plays the games and another one, which runs
  no bot, stores the result.

**References.** [GitHub Actions](github/actions.md) ·
[When the site does not redeploy](github/pages.md#when-the-site-does-not-redeploy)

!!! check "Result"
    When a pull request is merged, the `scores` branch gets a new ranking without
    anyone having to launch anything by hand, and `main` does not change.

---

### 📌 **T5.5 — The scoreboard on display**

**Requirement:** 4.2

The page gets a scoreboard screen that downloads `leaderboard.json` and draws the
table, with the score and the time of each bot. That screen plays no games: it merely
renders the data of a file the deployment has copied from the `scores` branch and
left next to the page. The download uses `{ cache: "no-store" }`, because otherwise
the browser may silently show yesterday's copy of a file that was updated an hour
ago.

The screen also handles the empty case. Before the first evaluation the file may
not exist yet, and the page has to say so with a message instead of failing.

**References.**
[Loading data without a backend](web-app/static-web/html-js.md#loading-data-without-a-backend)

!!! check "Result"
    A public scoreboard exists, and a bot that has just been merged appears in the
    ranking when the evaluation and the deployment finish, without anyone having
    intervened.

!!! success "End of Step 5"
    The project now runs itself. A pull request adds a bot, the checks say
    whether it is valid, the evaluation ranks it and the page shows the result.

---

## Step 6 — Shipping it

The project works, but it has not been delivered yet. What remains is how
somebody arriving from outside receives it: what they see first, whether they
can get it running on their own, and whether the team can defend the decisions
it has made.

---

### 📌 **T6.1 — The README as the front page**

**Requirement:** 5.1

The `README` fits on one screen and holds the essentials: what the game is, an
image or a short animation of somebody playing, a link to the playable page, a
link to the documentation, how to install it, how to add a bot and the license.
Right at the top go the badges for the tests and for the documentation build.

The `README` is the project's trailer, not its documentation. Anything longer
than a paragraph lives in the [documentation site](documentation/index.md) and
is linked from here. A `README` that grows beyond two screens is a documentation
site trying to escape.

**References.** [Documenting a project](documentation/documentation.md)

!!! check "Result"
    Somebody outside the project understands what it is about in thirty seconds
    and knows exactly where to click next.

---

### 📌 **T6.2 — A clean clone following your own instructions**

**Requirements:** 1.1, 2.3 and 5.1

Somebody from the team clones the repository from scratch on another machine,
or at least into a new directory with a new virtual environment, and does
exactly what the `README` and the bot tutorial say. They type the commands as
published, fix nothing from memory along the way, and write down everything that
fails.

The clean clone brings to light the step nobody got around to writing, because
the whole team has had it installed since week two. It is the only way to check
whether the published instructions work for somebody who does not know the
project.

**References.**
[Installation and usage](python-library/installation-and-usage.md)

!!! check "Result"
    A clean clone gets as far as a finished game and a working bot, using only
    what is written in the documentation.

---

### 📌 **T6.3 — Being able to explain it**

**Requirements:** all

Every requirement is checked at the oral defence. The team goes through the list and
prepares, for each one, what it is going to show: a URL, a command, a test or a pull
request.

Then it locates every decision that could have gone the other way: the
representation of the state, the size of the player interface, what a bot is allowed
to see, the scoring formula, the search algorithm chosen, or using Pages instead of
Streamlit. For each one, somebody on the team must be able to explain why it was
decided that way, also when an AI tool wrote the code.

When the reason is not obvious from reading the code, it gets written next to
the code or on the documentation page where somebody would go looking for it. A
comment explaining *why* something is the way it is outlives every comment
explaining *what* it does.

!!! check "Result"
    For any part of the project, somebody on the team answers the question "why
    is it built like this?" with a concrete reason.

---

**Next:** [Git](git/index.md) · [GitHub](github/index.md) · [Python library](python-library/index.md) · [Web app](web-app/index.md) · [Documentation](documentation/index.md) — the five sections, in depth.

**Also:** [The game](../game/index.md)
