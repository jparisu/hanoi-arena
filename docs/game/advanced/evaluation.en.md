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

Every bot plays 3 games on `easy`, 3 on `medium` and 50 on `hard`
([the levels](../rules.md#the-levels)).

In `easy` and `medium` the start is always the same, and a few games are enough. In
`hard`, a **seed** decides each start. All the bots get the same ones, and they change in
every official evaluation.

---

## The limits

A bot has 1 s per move, 1 s to be built and 30 s per game
([details](../upload-a-bot/player-api.md#the-limits)).

Going over any of them ends **that** game with a 0. People have
[other limits](web.md#the-time), which they can change.

---

## A bad bot never breaks the evaluation

A bot may hang, crash or return anything at all. Its game ends with a 0,
[the reason](../upload-a-bot/player-api.md#results) is written down and the evaluation
goes on.

!!! note "On Windows"
    An endless loop in a bot blocks the program. Stop it with Ctrl+C.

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

---

**Next:** [The scoreboard](scoreboard.md) — what `leaderboard.json` contains, field by
field.
