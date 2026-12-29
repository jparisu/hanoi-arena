# The scoreboard

The scoreboard is **a JSON file**, `leaderboard.json`,
[written by the evaluation](evaluation.md#how-it-is-published) and read by the web page.

---

## What is in the file

Seven keys, always present:

| Key | What it contains |
|---|---|
| `generated_at` | when it was generated, in UTC: `"2026-12-28T13:14:42Z"` |
| `config` | the settings of the run, enough to repeat it |
| `levels` | the levels that were played |
| `players` | who each bot is |
| `standings` | **the ranking**: one row per bot, already sorted |
| `level_results` | one row per bot and level |
| `games` | one row per game |

All times are in **milliseconds**.

### `standings`: the ranking

```json
{
  "rank": 1,
  "player": "recursive",
  "score": 56.605,
  "avg_move_ms": 0.015,
  "games": 56,
  "solved": 56,
  "failures": 0
}
```

| Field | Meaning |
|---|---|
| `rank` | place. Two bots with the same score share the place |
| `score` | total score: the mean of the three levels |
| `avg_move_ms` | time per move: the mean of the three levels |
| `games`, `solved`, `failures` | games played, solved and [failed](evaluation.md#a-bad-bot-never-breaks-the-evaluation) |

### `level_results`: bot and level

```json
{
  "player": "recursive",
  "level": "hard",
  "games": 50,
  "solved": 50,
  "failures": 0,
  "score": { "mean": 28.149, "std": 4.36, "min": 19.838, "max": 41.985 },
  "move_ms": { "mean": 0.012, "std": 0.002, "min": 0.01, "max": 0.016 }
}
```

`score` and `move_ms` hold the mean, the standard deviation, the minimum and the maximum
of the games of that level. `move_ms` is the time per move.

### `games`: every game

```json
{
  "player": "random",
  "level": "hard",
  "seed": 0,
  "result": "solved",
  "detail": "",
  "score": 0.07,
  "cost": 86814,
  "optimal": 61,
  "moves": 44475,
  "avg_move_ms": 0.01
}
```

| Field | Meaning |
|---|---|
| `seed` | the seed: it decides the start in `hard` and is given to the bot |
| `result` | how it ended ([the possible values](evaluation.md#a-bad-bot-never-breaks-the-evaluation)) |
| `detail` | if the bot failed, the explanation |
| `score` | score of the game, from 0 to 100 |
| `cost`, `optimal` | what it paid and the optimal cost |
| `moves` | moves made |
| `avg_move_ms` | mean time per move. It is `null` if the bot never answered |

??? info "The rest: `config`, `levels` and `players`"
    **`config`** — the first seed and the time limits.

    ```json
    { "seed": 0, "move_time_ms": 1000.0, "build_time_ms": 1000.0, "total_time_ms": 30000.0 }
    ```

    **`levels`** — one entry per level.

    ```json
    { "name": "hard", "pegs": 4, "discs": 7, "start": "random", "games": 50 }
    ```

    **`players`** — name, icon, authors and description of each bot. `origin` is
    `builtin` for a reference bot and `custom` for one submitted by pull request.

---

## What the page draws with this

- the **ranking**: the score on each level, the total score and the time per move;
- three **radar charts** that compare bots on each level: score, time per move and total
  time of a game (`moves` × `avg_move_ms`, on average). In the total time, a game that was
  not solved counts as the limit: 30 s;
- the **card** of each bot: mean, deviation, maximum and minimum on each level, and all its
  games. In `hard`, the seed of a game is a link to play it.

---

**Next:** [The web page](web.md) — the page that shows it.
