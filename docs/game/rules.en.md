# Game rules

The Towers of Hanoi are a game for **one player**. There are several **pegs** and a
tower of **discs** of different sizes. The goal is to take the whole tower to the
**last peg**, paying as little as possible.

```text
       peg 0          peg 1          peg 2 (target)

         1              ·              ·
        222             ·              ·
       33333            ·              ·
      4444444           ·              ·
```

---

## How to play

On each turn you move **one disc** from one peg to another, and you pay its **size**:
moving disc 3 costs 3. There are only two rules:

- only the **top** disc of a peg can move;
- a disc can **never** rest on a smaller one.

The game is solved when **every** disc is on the last peg.

!!! example "One move"
    From the position above, move disc 1 to peg 2:

    ```text
       peg 0          peg 1          peg 2 (target)

         ·              ·              ·
        222             ·              ·
       33333            ·              ·
      4444444           ·              1
    ```

    The move is written `(0, 2)`: from peg 0 to peg 2. There is no need to say
    which disc it is, because it is always the top one.

    Now disc 2 can go to peg 1, but not to peg 2, because it would rest on
    disc 1, which is smaller.

---

## The concepts

| Concept | How it is represented | Example |
|---|---|---|
| **Disc** | a number, which is its size: `1` is the smallest | `4` |
| **Peg** | a number, counting from `0` | `2` |
| **Position** | the discs of each peg, from bottom to top | `((4, 3, 2), (), (1,))` |
| **Move** | `(from peg, to peg)` | `(0, 2)` |
| **Cost** | the sum of the sizes of the discs you have moved | `26` |

---

## The levels

| Level | Pegs | Discs | Start |
|---|---|---|---|
| **easy** | 3 | 4 | the whole tower on the first peg |
| **medium** | 4 | 6 | the whole tower on the first peg |
| **hard** | 4 | 7 | each disc on a random peg |

In **hard**, a **seed** (a number) decides the start: the same seed always gives the
same game. On the [web page](advanced/web.md) you can also create games of your own.

---

## When it ends

- **Solved**: the whole tower is on the last peg.
- **Unsolved**: the time ran out. The game of a bot also ends this way if it makes an
  illegal move or crashes.

---

## The score

A game is measured on **two separate criteria**: score and time.

The score goes from 0 to 100 and compares what you paid with the least possible:

```text
score = 100 × optimal cost / cost paid       (0 if you do not solve it)
```

!!! example "A real case"
    The **medium** level can be solved paying 50. The `recursive` bot solves it
    paying 120, so its score is `100 × 50 / 120 = 41.7`.

A 100 means it cannot be done better, and a 50 that you paid twice what was needed.
The time per move is shown separately and **never** changes the score or the place in
the ranking.

---

## How large is the game?

Every disc can be on any peg, and within a peg only one order is possible. So there
are exactly `pegs ^ discs` positions:

| Pegs | Discs | Positions |
|---|---|---|
| 3 | 4 | 81 |
| 3 | 7 | 2,187 |
| 4 | 6 | 4,096 |
| 4 | 7 | 16,384 |
| 4 | 12 | 16,777,216 |

With 4 pegs, each extra disc makes the game four times larger.

!!! info "Honestly: which part is hard"
    - **With 3 pegs the game is solved.** The textbook recursion gives the cheapest
      solution from any start. The `recursive` bot already uses it and scores 100. There you can only tie.
    - **With 4 pegs and a random start lies the challenge.** No reference bot plays
      well there: `recursive` stays at about 28 points out of 100.
    - A computer can go through 16,384 positions, but a bot has **1 second per
      move**. The hard part is searching **well**, not just searching.

    That is why Hanoi is the example project and appears struck out in the list of
    games of the assignment: your game must be harder to solve by exhaustive
    search.

---

## Which search ideas apply

The game is a **search problem**: each position is a node, each legal move is an
edge with a cost, and you look for the cheapest path to the goal. These are the
ideas of the course that fit, and the question to ask yourself about each one:

| Idea | What it guarantees | Ask yourself |
|---|---|---|
| **Breadth-first (BFS)** | the solution with the **fewest moves** | is it also the cheapest one? |
| **Uniform cost** | the **cheapest** solution | how many positions does it visit before it gets there? Does that fit in 1 second? |
| **A\*** | the cheapest one, if the heuristic never overestimates (it is *admissible*) | how much does it save compared with uniform cost? |
| **Greedy or depth-limited** | nothing, but it is fast | how does it avoid walking in circles? |

!!! warning "Fewer moves is not always cheaper"
    With 4 pegs and 7 discs, in 1 out of every 5 positions **none** of the
    solutions with the fewest moves is the cheapest one. (We computed it with the
    solver of the project, over the 16,384 positions.)

!!! tip "How to start thinking about a heuristic"
    A heuristic estimates how much is left. For A\* to keep giving the cheapest
    solution, it can never estimate too much. Start with a simple question: if a
    disc is not on the target peg, how many times will it have to move, **at
    least**? And what does that cost? Then try to sharpen
    it: the closer it gets to reality without going over, the fewer positions you
    will visit.

### Remember positions, not states { #remember-positions }

The state a bot receives also includes the cost paid and the moves made. If you
come back to the same position by another path, the **state is different** even
though the discs are the same:

```python
from hanoiarena.game import apply_move, new_state

start = new_state([[2, 1], [], []])
back = apply_move(apply_move(start, (0, 1)), (1, 0))   # there and back

print(back == start)            # False: it has paid 2 and made 2 moves
print(back.pegs == start.pegs)  # True: it is the same position
```

A search that stores visited states never recognises a repeated position, and does
not end. Store `state.pegs`.

---

**Next:** [Getting started](advanced/getting-started.md) — install the package and
play a game. Or go straight to the [player API](upload-a-bot/player-api.md) to write
your bot.
