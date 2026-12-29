# Evaluation

The evaluation makes **every bot play the same games**, scores them, and writes a file
that the [web page](web.md) shows as a ranking.

```mermaid
flowchart LR
    R["🤖 Every<br/>bot"] --> G["🎮 The same<br/>games"]
    G --> S["📏 Score<br/>and time"]
    S --> J["📊 leaderboard.json"]
```

You can run it with `hanoi-evaluate`, and GitHub runs it by itself every week and every
time a change is merged.

---

## The games

| Level | Pegs | Discs | Start | Games |
|---|---|---|---|---|
| `easy` | 3 | 4 | the whole tower | 3 |
| `medium` | 4 | 6 | the whole tower | 3 |
| `hard` | 4 | 7 | random | 50 |

In `easy` and `medium` the start is always the same, and a few games are enough. In
`hard`, a **seed** decides each start. All the bots get the same ones, and they change in
every official evaluation.

---

## The limits

| Limit | Default | What it covers |
|---|---|---|
| Per move | 1 s | each call to `choose_move`, the first one included |
| Construction | 1 s | `create(seed)` |
| Total | 30 s | the whole game |

Going over any of them ends **that** game with a 0. People have
[other limits](web.md#the-time), which they can change.

!!! warning "The official time is measured on GitHub"
    Its servers are usually slower and more variable than a laptop. A bot that barely
    fits on your machine may run out of time there.

---

## A bad bot never breaks the evaluation

A bot may hang, crash or return anything at all. Its game ends, the reason is written
down and the evaluation goes on:

| Result | What happened |
|---|---|
| `solved` | the game is solved: the only one that gives points |
| `move_timeout` | one move took too long |
| `total_timeout` | the whole game took too long |
| `illegal_move` | the bot returned something that is not a legal move |
| `error` | `choose_move` raised an exception, or the process died |
| `build_timeout` | `create` took too long |
| `build_error` | `create` raised an exception |

All of them except `solved` and `total_timeout` are **failures**. `total_timeout` is not:
the bot plays badly, but within the rules.

??? info "How a bot that hangs is stopped"
    Each game is played in **its own process**. Python cannot stop a thread that does
    not answer, but it can kill a process.

    The process of the bot writes what it is doing, and since when, in shared memory,
    and the main process watches it. As soon as a limit is passed, it kills it. A bot
    that hangs costs a little over one second, not the whole game.

    There is one process per game, not per move, so that the bot can remember its plan
    from one move to the next.

    Windows lacks the mechanism used here (`fork`). There, games are played in the main
    process: a slow move also ends the game, but an endless loop blocks the program.
    Stop it with Ctrl+C.

---

## How the score is computed

In three steps:

1. **Each game** is worth `100 × optimal cost / cost paid`, or 0 if it is not solved.
2. **Each level** is worth the mean of its games.
3. **The bot** is worth the mean of its three levels. They all count the same.

The ranking is sorted **only** by that score. Two bots with the same score share the
place: after two firsts comes a third.

The **time per move** is the second criterion. It is published next to the score, but it
never changes the order or breaks a tie: it depends too much on the server.

### The reference bots

Score on each level with the default values (`--seed 0`):

| Level | 🎲 `random` | 🐿️ `greedy` | 🪆 `recursive` |
|---|---|---|---|
| `easy` | 3.4 | 70.3 | **100** |
| `medium` | 0.5 | 0.8 | 41.7 |
| `hard` | 0.2 | 0.2 | 28.1 |
| **Total** | **1.4** | **23.8** | **56.6** |

The table shows where there is room: with 3 pegs `recursive` cannot be improved, and
with 4 pegs almost everything is still to be done.

---

## Run it

```bash
# Every bot, the three levels
hanoi-evaluate

# Your bot against a reference, on two levels only
hanoi-evaluate --player my-bot --player recursive --level medium --level hard

# Other random starts, so you do not tune the bot to just a few
hanoi-evaluate --player my-bot --level hard --seed 100 --games 10
```

| Option | Default | Meaning |
|--------|---------|---------|
| `--out` | `results/leaderboard.json` | the file it writes |
| `--player` | all | evaluate only this bot; can be repeated |
| `--level` | all three | play only this level; can be repeated |
| `--games` | 3, 3 and 50 | games on each level |
| `--seed` | `0` | first seed of the random starts |
| `--move-time` | `1.0` | seconds for each move |
| `--build-time` | `1.0` | seconds to build the bot |
| `--total-time` | `30.0` | seconds for the whole game |
| `--no-subprocess` | off | play in the same process: faster, but a bot that does not answer blocks it |
| `--builtin-manifest` | `players/builtin/players.yaml` | the manifest of the reference bots |
| `--custom-manifest` | `players/custom/players.yaml` | the manifest of the submitted bots |

`hanoi-evaluate --help` shows this same list. The output file is **overwritten** on
every run.

---

## How it is published { #how-it-is-published }

```mermaid
flowchart LR
    M["🔀 Change merged<br/>into main"] --> E["⚙️ Evaluation"]
    C["📅 Every Monday"] --> E
    H["🖱️ By hand"] --> E
    E -->|"leaderboard.json"| S["🌿 Branch scores"]
    S --> P["⚙️ Pages"]
    P --> W["🌐 The scoreboard"]
```

1. The [**Evaluation**](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/evaluation.yml)
   workflow runs on every push to `main`, that is, every time a pull request is merged;
   also every Monday, and when somebody starts it by hand.
2. It saves `leaderboard.json` in the branch
   [`scores`](https://github.com/jparisu/hanoi-arena/tree/scores), which holds only
   scores. The `main` branch never contains results.
3. When it ends well, the **Pages** workflow publishes the site with the file of that
   branch.

!!! info "Why a separate branch"
    `main` is protected: nobody writes to it without a pull request, and neither does an
    automatic action. With a branch just for the scores, the action can publish without
    breaking that rule, and the history of results does not mix with the history of the
    code.

    Besides, the job that runs the bots **cannot write** to the repository. A different
    one writes, and it never runs the code of the bots.

---

**Next:** [The scoreboard](scoreboard.md) — what `leaderboard.json` contains, field by
field.
