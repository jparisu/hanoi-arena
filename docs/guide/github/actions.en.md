# GitHub Actions

**GitHub Actions** is the automation built into GitHub. You describe jobs in YAML
files under `.github/workflows/`, and GitHub runs them on its own machines
whenever something happens in the repository: a push, a pull request, a schedule,
a button press.

It is what turns "the tests pass on my laptop" into "the tests pass, provably, on
a clean machine, for every version we claim to support" — which is the only claim
a reviewer can act on.

---

## The vocabulary

```mermaid
flowchart LR
    E["event<br/>push · pull_request · schedule"] --> W["workflow<br/>one .yml file"]
    W --> J["job<br/>runs on one runner"]
    J --> S["step<br/>a command, or an action"]
```

| Term | What it is |
| --- | --- |
| **Workflow** | one YAML file in `.github/workflows/`. It has a `name`, an `on:` block and one or more jobs. |
| **Event** (`on:`) | what starts it: `push`, `pull_request`, `schedule`, `workflow_dispatch`, `workflow_run`. |
| **Job** | a unit that runs on one fresh virtual machine (`runs-on: ubuntu-latest`). Jobs run in parallel unless one `needs:` another. |
| **Step** | one thing inside a job: either `run:` (a shell command) or `uses:` (a reusable **action**, e.g. `actions/checkout@v7`). |
| **Runner** | the machine. GitHub's hosted Linux runners are free for public repositories. |
| **Matrix** | run the same job several times with different values — three Python versions, say. |
| **Artifact** | a file that a job stores on GitHub for another job, or a person, to pick up. |
| **Secret** | an encrypted value (`${{ secrets.NAME }}`) available to workflows, but **not** to workflows triggered by a fork. |

Three settings appear in every workflow in this repository and are worth learning
early:

- **`permissions:`** — what the automatic `GITHUB_TOKEN` may do. Start from
  `contents: read` and grant more only where it is needed. Here a single job can
  write to the repository: the one that [publishes the results](#two-jobs-each-with-the-least-privilege).
- **`concurrency:`** — a named queue. `cancel-in-progress: true` kills an older
  run of the same group when a new one starts, which is what you want for tests
  on a branch you are still pushing to.
- **`timeout-minutes:`** — a ceiling. Without one, a hung job burns until
  GitHub's own six-hour limit and tells you nothing useful.

---

## The workflows of this repository

Five files, each with a different trigger and a different job.

| Workflow | Runs when | Does |
| --- | --- | --- |
| [`tests.yml`](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/tests.yml) | every push to `main`, every PR | lint, type-check, test on 3 Python versions, and a quick evaluation |
| [`custom-players.yml`](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/custom-players.yml) | every PR, and every push to `main` that touches the submitted bots | check the bots in `players/custom/`, and only those |
| [`docs.yml`](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/docs.yml) | every push to `main`, every PR | build this site with `--strict` |
| [`evaluation.yml`](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/evaluation.yml) | every push to `main`, every Monday, or on demand | evaluate every bot and store the results in the `scores` branch |
| [`pages.yml`](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/pages.yml) | web or code changes, or when an evaluation finishes | build the web app and deploy it to Pages |

The first three **check** and are required to merge a pull request. The last two
**publish** and only act on what is already in `main`.

The YAML on this page is copied from those files, without most of their comments.
Where anything else is left out, you will see `# ...`.

---

## Running the tests

The everyday workflow. Notice the matrix, and what it is checking.

```yaml
name: Tests

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

concurrency:
  group: tests-${{ github.ref }}
  cancel-in-progress: true

jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    strategy:
      matrix:
        python-version: ["3.10", "3.12", "3.14"]
    steps:
      - uses: actions/checkout@v7

      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python-version }}
          cache: pip

      - name: Install
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[dev]"

      - name: Lint (ruff)
        run: ruff check .

      - name: Type check (mypy)
        run: mypy

      - name: Run tests
        run: pytest -q --ignore=tests/test_custom_players.py

      - name: Smoke-run the evaluation
        run: |
          echo "players: []" > "$RUNNER_TEMP/no-custom.yaml"
          hanoi-evaluate --games 1 \
            --custom-manifest "$RUNNER_TEMP/no-custom.yaml" \
            --out "$RUNNER_TEMP/leaderboard-smoke.json"
```

Four decisions in there are worth copying:

- **The matrix is the floor, the middle and the ceiling.** `pyproject.toml`
  promises `requires-python = ">=3.10"`. Testing on 3.10 is what makes that promise
  true; testing on 3.14 is what warns you early that it is about to stop being so.
- **Submitted bots are left out.** [Their own workflow](#checking-the-submitted-bots)
  checks them. That way a broken bot does not turn everybody else's pull requests
  red.
- **The trial evaluation writes to `$RUNNER_TEMP`**, the runner's temporary folder.
  It only proves that the command starts and finishes; it is not the official one.
- **`--games 1`.** One game per level is enough for a quick trial.

---

## Checking the submitted bots

A new bot arrives as a pull request, and this is the workflow that judges it:

```yaml
name: Custom players

on:
  push:
    branches: [main]
    paths:
      - "players/custom/**"
      - "tests/test_custom_players.py"
      - ".github/workflows/custom-players.yml"
  pull_request:
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: custom-players-${{ github.ref }}
  cancel-in-progress: true

jobs:
  custom-players:
    runs-on: ubuntu-latest
    timeout-minutes: 60
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false # this job runs the code of the bots

      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip

      - name: Install
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[dev]"

      - name: Lint the submitted players (ruff)
        run: ruff check players/custom

      - name: Type check the submitted players (mypy)
        run: |
          files=$(find players/custom -name '*.py')
          if [ -n "$files" ]; then mypy $files; else echo "No submitted players."; fi

      - name: Test the submitted players
        run: pytest -q tests/test_custom_players.py

      - name: Smoke-run the evaluation with the submitted players
        run: hanoi-evaluate --games 1 --out "$RUNNER_TEMP/leaderboard-custom.json"
```

`tests/test_custom_players.py` loads both manifests and requires every submitted bot
to:

- have a **unique name**. If another bot already uses it, submitted or shipped with
  the project, the check fails. It ignores case: `Greedy` clashes with `greedy`;
- not import the solver or other players;
- play every level of the ranking without errors, without hanging and without
  illegal moves. Not solving a game is allowed.

Two details:

- **`persist-credentials: false`.** `actions/checkout` leaves the token stored on the
  machine for the following steps. This job runs code that nobody has merged yet, so nothing is
  left within its reach.
- **There is nothing to edit when a bot is added.** The tests read the manifest, so
  every new line is covered by itself.

!!! warning "A check that is not required protects nothing"
    If **Custom players** is not among the
    [required checks](repository-configuration.md#required-status-checks), it turns
    red but the merge button stays active.

---

## Building the documentation

```yaml
name: Docs

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

concurrency:
  group: docs-${{ github.ref }}
  cancel-in-progress: true

jobs:
  build-docs:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v7

      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip

      - name: Install
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[docs]"

      - name: Build (strict)
        run: mkdocs build --strict
```

`--strict` turns MkDocs warnings — a broken internal link, a page missing from the
`nav` — into a failed build. Catching those in CI is the whole point; see
[MkDocs](../documentation/mkdocs.md).

!!! warning "Do not path-filter a required check"
    The `pull_request` trigger here is **not** filtered to `docs/**`, and that is
    deliberate.

    A workflow that is a *required status check* but does not run leaves its check
    permanently in the "Expected" state — and an expected check that never arrives
    blocks the merge **forever**. A player submission touches only
    `players/custom/`, so a `docs/**` filter here would make every single one of
    those PRs impossible to merge. Always running it is cheaper than the confusion.

    For the same reason, `custom-players.yml` filters its `push` trigger by path, but
    not its `pull_request` one.

---

## Evaluating the bots and storing the results

This workflow is different: it does not check a change, it **produces data** and
stores it in the repository.

```yaml
name: Evaluation

on:
  push:
    branches: [main] # every merged pull request
  schedule:
    - cron: "0 6 * * 1" # every Monday, 06:00 UTC
  workflow_dispatch:
    inputs:
      seed:
        description: "First seed of the random starts (empty: a new one for each run)"
        type: string
        required: false

permissions:
  contents: read

concurrency:
  group: evaluation
  cancel-in-progress: false
```

- **Three triggers.** Every merge into `main`, so that a new bot shows up in the
  ranking; every Monday, so that there are recent results with other starting
  positions; and `workflow_dispatch`, which puts a **Run workflow** button in the
  Actions tab, with a text box for each `input`.
- **`schedule` uses cron in UTC.** GitHub disables scheduled workflows in a
  repository with **no activity for 60 days** — a real trap for a project that goes
  quiet over a holiday.
- **`cancel-in-progress: false`.** Two evaluations at once would write the results at
  the same time. The second one waits.

### Why a separate branch

The results have to end up somewhere, and `main` is
[protected](repository-configuration.md#branch-protection-and-rulesets): the only way
in is a pull request, with a review and checks. That applies to bots too. There were
three ways out:

| Option | Problem |
| --- | --- |
| Let the workflow commit to `main` | it needs permission to bypass the protection, exactly what the protection prevents. The history also fills up with data commits. |
| Let it open a pull request with the results | somebody has to merge it every week. If nobody does, the ranking goes stale. |
| **Let it commit to another branch** | neither of those: `main` stays closed and nobody has to step in. |

This repository uses the third. The branch is called **`scores`** and holds only the
results: `leaderboard.json` and a two-line `README.md`. It shares no history with
`main`, it is never merged and nobody edits it by hand. In exchange, its history is
the history of the ranking: one commit per evaluation.

`main`, for its part, never contains results: the `results/` folder is in
`.gitignore`.

### Two jobs, each with the least privilege

Evaluating the bots means running code written by other people. Storing the results
needs write permission. **The two must not happen in the same job**: a malicious bot
could use that permission to change the repository.

```mermaid
flowchart LR
    E["job evaluate<br/>runs the bots<br/>read-only"] -->|"artifact<br/>leaderboard.json"| P["job publish<br/>does not run the bots<br/>can write"]
    P -->|commit| S[("branch scores")]
```

The first one runs the bots and cannot write:

```yaml
jobs:
  evaluate:
    runs-on: ubuntu-latest
    timeout-minutes: 350
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false

      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"

      - name: Install
        run: |
          python -m pip install --upgrade pip
          pip install -e .

      - name: Evaluate every bot
        env:
          SEED: ${{ inputs.seed }}
        run: |
          hanoi-evaluate --seed "${SEED:-$((GITHUB_RUN_NUMBER * 100))}" \
            --out results/leaderboard.json

      - uses: actions/upload-artifact@v4
        with:
          name: leaderboard
          path: results/leaderboard.json
          if-no-files-found: error
```

The second one can write and runs nothing from the project. It does not even download
it: all it receives is the results file.

```yaml
jobs:
  # ...
  publish:
    needs: evaluate
    # A manual run on another branch evaluates that branch, but publishes nothing.
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      contents: write
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: leaderboard

      - name: Commit the results to the branch scores
        # A push made with this token starts no workflow, so there is no loop.
        env:
          REMOTE: https://x-access-token:${{ github.token }}@github.com/${{ github.repository }}.git
        run: |
          git init --quiet --initial-branch scores scores
          cd scores
          git remote add origin "$REMOTE"
          # The first time there is no such branch: the commit below starts it.
          branch=$(git ls-remote origin refs/heads/scores)
          if [ -n "$branch" ]; then
            git fetch --quiet --depth 1 origin refs/heads/scores
            git reset --soft FETCH_HEAD
          fi
          # Only what is added here is in the commit, so the branch holds two files.
          mv ../leaderboard.json .
          echo "# Scores of Hanoi Arena" > README.md
          echo "Written by the Evaluation workflow of the main branch. Do not edit." >> README.md
          git add leaderboard.json README.md
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git commit --quiet --allow-empty -m "chore(scores): evaluate $GITHUB_SHA"
          git push --quiet origin HEAD:refs/heads/scores
```

This is the principle of **least privilege**: each piece has only the permission it
needs, for as short a time as possible. The details that make it work:

- **`permissions` goes in the job.** The workflow-level block grants `contents: read`;
  only `publish` extends it.
- **`needs: evaluate`** makes `publish` wait, and keeps it from running if the
  evaluation fails. A broken evaluation does not wipe out good results.
- **`if: github.ref == 'refs/heads/main'`** lets you try the workflow by hand from
  another branch without publishing anything.
- **The artifact is the only bridge.** Each job has its own machine, so a file only
  gets from one to the other by being uploaded and downloaded.
- **The `inputs` go through `env:`.** Writing `${{ inputs.seed }}` directly inside
  `run:` pastes that text into the script, and whoever typed it could slip in a
  command.
- **`git reset --soft FETCH_HEAD`** places the new commit after the last one of the
  branch, without bringing its files. That is how the history is kept.
- **`timeout-minutes: 350` is a calculation, not a guess.** Each game has a limit of
  30 s. In the worst case, a bot spends 30 s in each of its 56 games: 28 minutes. Almost
  six hours, the most GitHub allows, is room for 12 bots like that, and a normal one
  takes a few seconds.

!!! danger "Never write a CI-skip marker in an automated commit"
    Putting `[skip ci]` in a commit message suppresses the `push` and `pull_request`
    workflows of that commit, **all** of them, not just the one you had in mind. It is
    enough for the text to appear in the message, even if only to talk about it. That
    is why the message here is a plain `chore(scores): evaluate` and the evaluated
    commit.

---

## Deploying the web app — and the trap in it

```yaml
name: Pages

on:
  push:
    branches: [main]
    paths:
      - "web/**"
      - "src/**"
      - "players/**"
      - "scripts/build_web.py"
      - ".github/workflows/pages.yml"

  workflow_run:
    workflows: ["Evaluation"]
    types: [completed]

  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: false

jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    if: >-
      github.event_name != 'workflow_run' ||
      github.event.workflow_run.conclusion == 'success'
    steps:
      - uses: actions/checkout@v7
        with:
          ref: main

      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"

      - name: Fetch the latest scores
        run: |
          branch=$(git ls-remote origin refs/heads/scores)
          if [ -n "$branch" ]; then
            git fetch --quiet --depth 1 origin refs/heads/scores
            mkdir -p results
            git show FETCH_HEAD:leaderboard.json > results/leaderboard.json
          else
            echo "No scores yet: the first Evaluation run will create them."
          fi

      - name: Assemble web assets
        run: python scripts/build_web.py

      - name: Upload Pages artifact
        uses: actions/upload-pages-artifact@v5
        with:
          path: web

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v5
```

The results are on another branch, so `main` alone is not enough to build the site.
The **Fetch the latest scores** step brings `leaderboard.json` from `scores`, and
`build_web.py` copies it next to the page. If the branch does not exist yet, the site
is deployed anyway, without a ranking.

One question remains: how does Pages find out that there are new results? The natural
answer would be a `push` trigger on the `scores` branch. **It would not work**, and
the reason is the most useful fact about GitHub Actions on this whole page:

!!! warning "A commit made with `GITHUB_TOKEN` raises no `push` event"
    GitHub starts no `push` workflows for commits pushed with the default
    `GITHUB_TOKEN`. It is how infinite loops are prevented: a workflow that committed
    would trigger itself forever.

    The documented way out is **`workflow_run`**: react to the Evaluation *workflow*
    finishing, not to its commit.

The full route, from a bot being merged to it being visible on the site:

```mermaid
flowchart LR
    M["merge into main"] --> E["workflow<br/>Evaluation"]
    E -->|commit| S[("branch scores")]
    E -->|workflow_run| P["workflow<br/>Pages"]
    S -->|git fetch| P
    P --> W["the site, with the<br/>new ranking"]
```

Three more details:

- **The `if:` guard** avoids deploying when the evaluation failed, because there is
  nothing new. Triggers other than `workflow_run` carry no conclusion, so they always
  pass the condition.
- **`cancel-in-progress: false`**, following GitHub's own Pages guidance: cancelling
  mid-publish can leave a deployment half-applied. Better to queue than to cancel.
- **`workflow_run` matches by name.** The text `"Evaluation"` must be the same as the
  `name:` of `evaluation.yml`. If you rename one and not the other, there is no error:
  the site simply stops being updated.

---

## Keeping actions up to date

`.github/dependabot.yml` asks GitHub to open a pull request when an action or a
dependency has a new version:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: "/"
    schedule:
      interval: monthly
    commit-message:
      prefix: "chore(ci)"
    labels: [dependencies]
    groups:
      actions:
        patterns: ["*"]

  # ...
```

Grouping the bumps into one PR per month is the difference between a useful
reminder and a stream of noise you learn to ignore.

---

## Reading a failed run

1. The PR shows a red ✗. Click **Details**.
2. Pick the failed job in the left column; the failed step is expanded already.
3. Read the **first** error, not the last. Everything after it is usually fallout.
4. Reproduce it locally with the exact command from the step — `pytest -q`,
   `ruff check .`, `mkdocs build --strict`. They are the same commands on purpose.
   If **Custom players** fails, it is `pytest -q tests/test_custom_players.py`.
5. **Re-run jobs** in the top right is for genuinely flaky infrastructure, not for
   hoping a real failure goes away.

---

**Next:** [GitHub Pages](pages.md) — where the Pages workflow publishes to.

**Also:** [Repository configuration](repository-configuration.md) · [Testing](../python-library/testing.md)
