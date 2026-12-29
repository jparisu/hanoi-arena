# Guide

The tools a project like this is built and shipped with: version control,
collaborative work on GitHub, Python packaging and testing, the web app people
actually open, and the documentation site.

None of it is specific to the Towers of Hanoi: the same steps apply to the game
your team builds.

---

## Start here

<div class="grid cards" markdown>

- :material-format-list-checks:{ .lg .middle } **[Step-by-step guide](step-by-step.md)**

    ---

    The whole project, from an empty repository to a published ranking of bots, as
    one ordered list of tasks. Each task says what to do, which requirement of the
    assignment it meets, where the technique is explained and which result you
    should be able to see at the end.

    **If you do not know where to start, start here.**

</div>

---

## The five sections

```mermaid
flowchart LR
    G["1 · Git"] --> H["2 · GitHub"]
    H --> P["3 · Python"]
    P --> W["4 · Web"]
    W --> D["5 · Docs"]
```

<div class="grid cards" markdown>

- :material-source-branch:{ .lg .middle } **[1 · Git](git/index.md)**

    ---

    Version control: how it works, the commands you need, and how to undo
    changes.

- :material-github:{ .lg .middle } **[2 · GitHub](github/index.md)**

    ---

    The collaborative flow: pull requests, reviews, Actions, repository
    protection, Pages.

- :material-language-python:{ .lg .middle } **[3 · Python library](python-library/index.md)**

    ---

    Packaging, structure, API design, installation and testing.

- :material-web:{ .lg .middle } **[4 · Web app](web-app/index.md)**

    ---

    Putting a face on the project: [Streamlit](web-app/streamlit/index.md) or a
    [static page](web-app/static-web/index.md), and where each one is hosted.

- :material-book-open-page-variant:{ .lg .middle } **[5 · Documentation](documentation/index.md)**

    ---

    Docs that live in the repository, built with MkDocs and published on Read
    the Docs.

</div>

!!! tip "You do not have to read them in order"
    The sections are mostly independent. Read them in order if you are starting
    from scratch; jump straight to [Python library](python-library/index.md) or
    [Documentation](documentation/index.md) if you already know Git and GitHub.

---

## Which page helps with each requirement

The requirements are those of the assignment, published on Canvas, which has the
last word. The tasks are those of the [step-by-step guide](step-by-step.md).

| Requirement | What it asks for | Tasks | Where it is explained |
| --- | --- | --- | --- |
| **1.1** | the game as a Python library, playable from code | T0.2, T1.1 to T1.7 | [Python library](python-library/index.md) |
| **1.2** | a web page to play a complete game | T4.2 to T4.5 | [Web app](web-app/index.md) |
| **1.3** | the web page, published at a URL | T4.1, T4.5 | [Hosting](web-app/hosting.md) · [GitHub Pages](github/pages.md) |
| **2.1** | a public API to write bots | T2.1 to T2.4 | [API](python-library/api.md) |
| **2.2** | automatic tests for new bots | T2.4, T2.5 | [Tests](python-library/testing.md) · [GitHub Actions](github/actions.md) |
| **2.3** | published documentation, with a reference and a tutorial | T0.5, T2.6 | [Documentation](documentation/index.md) |
| **3.1** | a bot of your own | T3.1 to T3.4 | [Step-by-step guide](step-by-step.md) |
| **3.2** | a bot for another team's game | T3.5 | [Pull requests](github/pull-requests.md) |
| **3.3** | an external bot, reviewed and merged | T3.6 | [Pull requests](github/pull-requests.md) |
| **4.1** | a ranking with every bot | T3.3, T5.1 to T5.3 | [The evaluation](../game/advanced/evaluation.md) |
| **4.2** | the ranking publishes and updates itself | T5.4, T5.5 | [GitHub Actions](github/actions.md) · [GitHub Pages](github/pages.md) |
| **5.1** | a public, tidy repository | T0.1, T6.1 | [First steps](github/first-steps.md) · [Organization](python-library/organization.md) |
| **5.2** | branches, pull requests and a protected `main` | T0.3 | [Workflow](github/workflow.md) · [Repository configuration](github/repository-configuration.md) |
| **5.3** | tests that run on every pull request | T0.4, T1.6 | [Tests](python-library/testing.md) · [GitHub Actions](github/actions.md) |

---

## This repository is the worked example

The files and workflows the guide shows are those of this repository, sometimes
trimmed. When a snippet is only an illustration, the page says so. The
[The game](../game/index.md) section documents the result.

!!! warning "Use it as a guide, not as a template"
    Do not copy the whole structure. Your team has to understand the one of its own
    project and be able to defend it.

| The guide explains | You can see it running in |
| --- | --- |
| [`pyproject.toml` and the `src/` layout](python-library/organization.md) | [`pyproject.toml`](https://github.com/jparisu/hanoi-arena/blob/main/pyproject.toml) |
| [Designing a public API](python-library/api.md) | [The game → Player API](../game/upload-a-bot/player-api.md) |
| [Writing tests](python-library/testing.md) | [`tests/test_players.py`](https://github.com/jparisu/hanoi-arena/blob/main/tests/test_players.py) |
| [Pull requests and their templates](github/pull-requests.md) | [`.github/PULL_REQUEST_TEMPLATE/`](https://github.com/jparisu/hanoi-arena/tree/main/.github/PULL_REQUEST_TEMPLATE) |
| [GitHub Actions](github/actions.md) | [`.github/workflows/`](https://github.com/jparisu/hanoi-arena/tree/main/.github/workflows) |
| [GitHub Pages](github/pages.md) and a [static web app](web-app/static-web/index.md) | [the live game](https://jparisu.github.io/hanoi-arena) |
| [MkDocs](documentation/mkdocs.md) and [Read the Docs](documentation/readthedocs.md) | this site |
