# Maintaining Hanoi Arena

Notes for repository maintainers. Contributors should read
[CONTRIBUTING.md](../CONTRIBUTING.md) instead.

## First-time setup

These steps cannot be done from the repository itself. Do them once, in this order.

- [ ] **Create the repository** `jparisu/hanoi-arena` on GitHub: public and empty
      (no README, licence or `.gitignore`), and push `main`. Check first with
      `git status --ignored` that `tmp/`, `.claude/` and `results/` stay out.
- [ ] **Allow Actions.** In **Settings → Actions → General**, allow at least the
      actions created by GitHub, which are the only ones used here. In *Workflow
      permissions*, the read-only option is enough: each workflow asks for what it
      needs.
- [ ] **Turn on Pages.** In **Settings → Pages → Source**, choose **GitHub
      Actions**; see [GitHub Pages](#github-pages). The first Pages run fails if it
      started before this step: run it again.
- [ ] **Create the labels** `dependencies` (used by Dependabot) and
      `code-of-conduct` (used by an issue template). The other templates use `bug`
      and `enhancement`, which GitHub creates by default.
- [ ] **Import the docs** in Read the Docs; see [Read the Docs](#read-the-docs).
- [ ] **Run the first evaluation.** The first push starts it. If it did not finish
      well, start it by hand: **Actions → Evaluation → Run workflow**. It creates
      the branch `scores`; then Pages runs by itself, and the scoreboard of the web
      page must show the three built-in bots.
- [ ] **Protect `main`**; see [Protecting `main`](#protecting-main).
- [ ] **Open the demo bot pull request.** The practice statement links to
      `pull/6` as the example of a new bot. GitHub numbers issues and pull requests
      together, and those of Dependabot count too, so the demo will be number 6 only
      if exactly five were opened before it. Otherwise, change the link in the
      statement. It also proves that the **Custom players** check works.

## Protecting `main`

In **Settings → Rules → Rulesets → New branch ruleset**, set *Enforcement status*
to **Active**, target **only the default branch**, and enable:

- **Restrict deletions** and **Block force pushes**.
- **Require a pull request before merging**, with 1 approval. Nobody can approve
  their own pull request: if you maintain this alone, add the *Repository admin*
  role to the bypass list, for pull requests only.
- **Require status checks to pass**, with **Require branches to be up to date
  before merging**, and these five checks:

| Check | Workflow |
|-------|----------|
| `test (3.10)` | Tests |
| `test (3.12)` | Tests |
| `test (3.14)` | Tests |
| `build-docs` | Docs |
| `custom-players` | Custom players |

These are the names of the *jobs*, which is what GitHub asks for. If you change a
job name or the Python versions of the matrix, change them in the ruleset too.

**`custom-players` must be required.** It is the only check that judges a submitted
bot, and the one that rejects a duplicated name. Without it, a bot with a repeated
name could be merged, and the evaluation would leave it out with just a warning in
its log. *Up to date* matters for the same reason: two open pull requests can use
the same name, and only the second one to be merged can notice.

> **Never add a `paths:` filter to the `pull_request` trigger of a required
> check.** GitHub shows a required check that did not run as "Expected" forever,
> which blocks the merge. A pull request with a new player touches only
> `players/custom/`.

## The branch `scores`

[`evaluation.yml`](workflows/evaluation.yml) evaluates every bot on each push to
`main`, every Monday, and by hand. It commits `leaderboard.json` to the branch
`scores`, which has its own history and holds only scores. Then
[`pages.yml`](workflows/pages.yml) publishes the site with that file.

- **Leave the branch unprotected**, or let GitHub Actions write to it. A ruleset
  that covers all branches would block the evaluation.
- Do not edit it or merge it into `main`. If it is deleted, the next evaluation
  creates it again, without the old history.
- The bots run in a job that can only read the repository. A separate job, which
  runs no code of the repository, writes the scores. Keep them apart.
- Each run uses new random starts, so the scores change a little from run to run.
  The first seed is in the results, in `config`. To repeat a run, start the
  workflow by hand with that seed.
- A slow bot can use 28 minutes. The job stops after almost 6 hours, the most that
  GitHub allows, and then publishes
  nothing: the previous scores stay. If that happens, look for the slow bots before
  raising `timeout-minutes`.

GitHub **disables `schedule:` triggers after 60 days without activity in the
repository** and emails the owner. Turn the workflow on again from the Actions tab
when the course starts.

## GitHub Pages

**Settings → Pages → Build and deployment → Source: GitHub Actions.** The
[`pages.yml`](workflows/pages.yml) workflow assembles and deploys the site.

> **It must be "GitHub Actions", not "Deploy from a branch".** Branch-based
> serving can only publish files committed to the repo, and the browser bundle
> `web/py.zip` is *generated* by [`build_web.py`](../scripts/build_web.py) and is
> git-ignored, so the app would never start. If `deploy-pages` fails with "Get
> Pages site failed", this setting is why.

## Read the Docs

The docs are published by Read the Docs, configured by
[`.readthedocs.yaml`](../.readthedocs.yaml). It only builds a repository that has
been **imported once, by hand**:

1. Sign in at [readthedocs.org](https://readthedocs.org) with GitHub and **Import a
   Project**.
2. Pick `jparisu/hanoi-arena` and accept the webhook it offers.
3. Check that the **slug** is `hanoi-arena`: it is the hostname,
   `https://<slug>.readthedocs.io`. If it is another one, search the repository for
   `hanoi-arena.readthedocs.io` and change every link, and tell whoever maintains
   the practice statement.
4. Leave the project **language in English**. All the links use `/en/latest/`,
   where `en` is that setting. The site itself holds both languages: Spanish at
   `/en/latest/` and English at `/en/latest/en/`.

[`docs.yml`](workflows/docs.yml) only *builds* the site as a check
(`mkdocs build --strict`) and discards the output. Without the import there are **no
published docs at all**, even with a green `Docs` workflow.

## Reviewing a new-player PR

Your review is the security and correctness gate. GitHub does not run the workflows
of a first-time contributor until you press **Approve and run**: have a look at the
code before that, because the checks execute it.

1. **Design** — one file in `players/custom/` and one entry in
   `players/custom/players.yaml`. Without the entry the bot is never
   played, and CI is still green. A submission must not touch anything else,
   `players/builtin/` and the tests included.
2. **Correctness** — CI green. **Custom players** plays every level and
   checks the name, the identity, the moves, the time, and that the bot imports
   neither the solver nor another player. **Tests** skips submitted bots on purpose,
   so a broken one fails only its own check.
3. **No malware** — read the code in full. Reject on sight: network, filesystem,
   subprocess, `eval`/`exec`, `os`/`sys` manipulation, obfuscation, or attempts to
   read secrets, the solver or the state of the evaluation.

Pull requests from forks run with a **read-only token and no secrets**, so a bot
cannot change the repository during CI, but it *does* execute.

After the merge, the evaluation and the scoreboard update by themselves.

## Never write a CI-skip token in a commit message

GitHub looks for `[skip ci]` and its variants in the **whole** commit message,
subject and body, and then starts **no** workflow for that push, even if the token
is only quoted. Describe it ("the skip-CI token") instead of pasting it. Inside a
file it is harmless.
