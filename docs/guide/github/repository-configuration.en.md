# Repository configuration

The [workflow](workflow.md) and the [Actions](actions.md) only *help* if the team
actually follows them. This page is about making them **enforced**: configuring
the repository so that `main` cannot be broken by accident, and every change goes
through a reviewed, tested pull request.

!!! info "Order matters"
    You can require pull requests and reviews from day one. CI checks can only be
    required once they exist, and they are explained on the next page,
    [GitHub Actions](actions.md). Come back then to
    [Required status checks](#required-status-checks).

---

## Branch protection and rulesets

By default, anyone with write access can push straight to `main`. A **ruleset**
(the modern replacement for classic *branch protection rules*) locks that down.
In **Settings → Rules → Rulesets → New branch ruleset**, target the `main` branch
and enable, at minimum:

- **Restrict deletions** and **Block force pushes** — `main`'s history cannot be
  deleted or rewritten.
- **Require a pull request before merging** — no direct pushes to `main`; every
  change arrives as a pull request.

Also set **Enforcement status** to **Active**: a disabled ruleset protects nothing.

With this, `main` is safe from accidental direct commits, and the
[workflow](workflow.md) becomes the *only* way in.

```mermaid
flowchart LR
    D[Direct push to main] -->|blocked| X((✗))
    B[Branch] --> PR[Pull request]
    PR -->|review + checks pass| M[main]
```

!!! note "Protect `main`, not every branch"
    This repository has a second permanent branch, `scores`, where a workflow stores
    the results of the bots. The ruleset targets only `main`: if it covered every
    branch, that workflow could not write. See
    [Why a separate branch](actions.md#why-a-separate-branch).

---

## Required reviews

Inside the "Require a pull request" rule, set **Require approvals** to at least
**1**. Now a pull request cannot be merged until a teammate has reviewed and
approved it — the four-eyes principle, enforced. Nobody can approve their own pull
request, so you need at least two people.

Two related options are worth knowing:

- **Dismiss stale approvals when new commits are pushed.** If the author pushes
  more changes after an approval, the approval is cleared and the reviewer must
  look again — so nobody merges code that was never actually reviewed.
- **Require review from Code Owners.** If you add a `CODEOWNERS` file, changes to
  certain paths must be approved by their designated owner.

---

## Required status checks

This is where the [Actions](actions.md) come in. Enable **Require status checks
to pass before merging** and add the checks that must be green. GitHub names them
after the **job**, not the workflow. In this repository there are five:

| Check | Workflow | What it guarantees |
| --- | --- | --- |
| `test (3.10)`, `test (3.12)`, `test (3.14)` | Tests | the tests pass on every Python version |
| `custom-players` | Custom players | submitted bots follow the rules and repeat no name |
| `build-docs` | Docs | the documentation builds without warnings |

**`custom-players` is easy to forget, and it is the one that judges the bots.** Without
it, a bot that fails, or that repeats another one's name, could be merged with its check
in red. The Evaluation and Pages workflows are not on the list: they do not run on pull
requests.

!!! tip "Not showing up in the search box?"
    GitHub suggests the checks that have already run in the repository. Open a first
    pull request, let them finish and come back to this screen.

!!! warning "A required check must be able to run on every PR"
    If you mark a path-filtered workflow as required, any pull request that does
    not touch those paths leaves the check in the "Expected" state forever, and
    the merge button never unlocks. This is why
    [`docs.yml`](actions.md#building-the-documentation) has no `paths` filter on
    its `pull_request` trigger.

A pull request whose checks are red can then no longer be merged, no matter who
approves it. Automated quality gates and human review reinforce each other:

- the machine catches what humans miss (a failing test, a typo, a broken link);
- the human catches what machines miss (bad design, unclear code, wrong
  approach).

!!! tip "Also require the branch to be up to date"
    The option **Require branches to be up to date before merging** forces a pull
    request to include the latest `main` before it can merge, so the checks ran
    against what will actually land — not against a stale base. It matters here: if two
    open pull requests use the same bot name, both are green on their own. Only the
    second one, once updated with the first already merged, can detect the duplicate.

---

## Other useful settings

A few more settings keep the repository tidy, mostly under **Settings → General**
and the ruleset:

| Setting | What it buys you |
|---|---|
| **Automatically delete head branches** | the branch is removed when the PR merges: no manual cleanup, no dead branches piling up |
| **Require linear history** | forbids merge commits on `main`, keeping the history a straight line (pairs well with *squash* merges) |
| **Require signed commits** | only commits with a verified signature may land; see [Commit signing](workflow.md#commit-signing) |
| **Require conversation resolution** | no review comment is silently dropped: it must be marked resolved before merging |

---

## Good practices

Configuration enforces rules, but a healthy project also depends on habits the
settings cannot check:

- **Pull requests with well-written commits.** Small, atomic commits with clear
  messages (see [Workflow § Commit best practices](workflow.md#commit-best-practices))
  make review fast and the history readable.
- **Green before review.** Get the checks passing before you ask a teammate to
  review — do not spend their time on something CI would have caught.
- **Balanced contribution.** On a team assignment, everyone should open pull
  requests and everyone should review them. The **Insights → Contributors** page
  makes the balance (or imbalance) visible.
- **Review kindly and concretely.** Comment on the code, not the person; suggest,
  do not just reject.

Together, the enforced rules and these habits are what let a team move quickly
*without* breaking `main` or stepping on each other's work.

!!! danger "Scheduled workflows are disabled after 60 days of inactivity"
    GitHub turns off `schedule:` triggers in a repository with no activity for
    two months, and tells you only by email. If the weekly evaluation no longer runs
    after a holiday, check this first and re-enable it from the Actions tab.

---

**Next:** [GitHub Actions](actions.md) — the workflows behind the required checks.

**Also:** [Pull requests](pull-requests.md)
