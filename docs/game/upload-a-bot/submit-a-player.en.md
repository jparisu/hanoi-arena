# Submit a new player

To get your bot into the ranking, you send it in a **pull request**. Automatic checks
test it, a person reviews it and, if everything is fine, merges it.

```mermaid
flowchart LR
    F["1 · Fork<br/>and branch"] --> A["2 · Your file<br/>players/custom/"]
    A --> M["3 · One entry<br/>in players.yaml"]
    M --> V["4 · Verify<br/>locally"]
    V --> PR["5 · Open<br/>the PR"]
```

---

## Before you start: the rules

### The bot must be your own { #own-work }

- Your team implements **all** of it, without reusing other bots or their code.
- Submitting a bot that already exists with other parameters, such as the time or the
  search depth, is not valid either.
- You must be able to **explain and defend** its strategy. If an AI helped you, follow
  the rules of your course.

You may use the Python standard library, `hanoiarena.game`, `hanoiarena.levels` and
`hanoiarena.player`. A bot that imports anything from this list is rejected
automatically:

| Forbidden import | Why |
|---|---|
| `hanoiarena.solver` | it already knows the exact solution: the exercise is to find it yourself |
| `hanoiarena.evaluation` | it is the machinery that judges the bots |
| `players` | they are other people's bots |

### The name must be unique

The name is what `get_name()` returns. It cannot match the name of **any** other bot,
submitted or built-in (`random`, `greedy`, `recursive`). Case is ignored: `Greedy` is
taken too.

If the name is repeated, the **Custom players** check fails and the pull request
cannot be merged.

---

## Step 1 — Fork and branch

Fork [`jparisu/hanoi-arena`](https://github.com/jparisu/hanoi-arena), clone your
fork and create a branch:

```bash
git clone https://github.com/<your-user>/hanoi-arena
cd hanoi-arena
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
git checkout -b add-my-bot
```

---

## Step 2 — Add the file of your bot

Create `players/custom/<your_bot>.py` with your class. The structure is in the
[example of the player API](player-api.md#start-by-copying-this).

---

## Step 3 — Register it in the manifest

Add **exactly one entry** at the end of
[`players/custom/players.yaml`](https://github.com/jparisu/hanoi-arena/blob/main/players/custom/players.yaml),
below `players:`:

```yaml
players:
  - file: my_bot.py
    class: MyBot
```

| Field | Meaning |
|-------|---------|
| `file` | the `.py` file, looked up in `players/custom/` |
| `class` | the name of your class |

The name, the authors, the description and the icon come from the class, so they are
not repeated here.

---

## Step 4 — Verify locally

These are the same checks the pull request will run:

```bash
ruff check players/custom              # style and obvious mistakes
mypy players/custom/my_bot.py          # types
pytest tests/test_custom_players.py    # name, imports and games without failures
```

Now look at its score, compared with `recursive`:

```bash
hanoi-evaluate --player my-bot --player recursive
```

`my-bot` is the name returned by `get_name()`, not the name of the file. The tests say
whether your bot **works**; the evaluation says whether it is **good**, and it is also
stricter with the time.

---

## Step 5 — Open the pull request

Push your branch and open a PR from your fork. The description already contains the
submission checklist: complete it.

Three checks run on every push to the PR:

| Check | What it looks at |
|---|---|
| **Custom players** | your bot: style, types, unique name, allowed imports, and games of the three levels without a single failure |
| **Tests** | that the rest of the project still works, on three Python versions |
| **Docs** | that the documentation builds without warnings |

All three are required: **with one in red, it cannot be merged**.

If any of that is new to you, the [Guide](../../guide/index.md) covers
[forks and branches](../../guide/github/workflow.md),
[pull requests](../../guide/github/pull-requests.md) and
[what the CI checks do](../../guide/github/actions.md).

---

## Acceptance criteria { #acceptance-criteria }

Your PR is merged only if it meets **all three**:

| | Criterion | What is checked |
|---|---|---|
| 1 | **Design** | one file in `players/custom/` and one manifest entry; minimal, readable code |
| 2 | **Correctness** | the checks in green: legal moves, no exceptions, and every move on time |
| 3 | **No malicious code** | the reviewer reads the code: no network, files, subprocesses, `eval`/`exec` or obfuscated code. No external dependencies either |

You do not have to solve every game: an unsolved one scores 0, but it does not stop
the bot from being merged. **Failing** does.

---

## After it is merged

There is nothing else to do. When the PR is merged, the evaluation runs by itself, with
every bot, and when it ends the
[scoreboard](https://jparisu.github.io/hanoi-arena) is updated.

---

**Next:** [Evaluation](../advanced/evaluation.md) — which games your bot plays and how
they are scored.
