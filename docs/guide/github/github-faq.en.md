# FAQ

Common questions about GitHub and the collaborative workflow. Each answer links
to the page where the topic is covered in full.

??? question "Do I have to pay to use GitHub?"
    No. A free account covers everything in this guide: public *and* private
    repositories, unlimited collaborators, GitHub Actions and GitHub Pages. Paid
    plans add higher limits and organization features you will not need here.

??? question "Git asks for a password when I push, but my GitHub password is rejected. Why?"
    GitHub stopped accepting account passwords for Git operations. Push over
    HTTPS with a **Personal Access Token** in place of the password, or set up an
    **SSH key**. See [First steps § Create an account](first-steps.md#create-an-account).

??? question "A check on my pull request is red. What do I do?"
    Open the failing check in the **Actions** tab and read its log — it names
    exactly what failed. Every check is a command you can run locally
    (`ruff check .`, `mypy`, `pytest -q`, `mkdocs build --strict`); fix the
    problem, push again, and the check re-runs. See
    [GitHub Actions § Reading a failed run](actions.md#reading-a-failed-run).

??? question "The `custom-players` check is red and my bot works. Why?"
    Look at the name first: if `get_name` returns one that another bot already uses,
    submitted or shipped with the project, the check fails even if only the case
    differs. It also fails if the bot imports the solver or another player. Locally:
    `pytest -q tests/test_custom_players.py`. See
    [GitHub Actions § Checking the submitted bots](actions.md#checking-the-submitted-bots).

??? question "My check says 'Expected' and never runs, so I cannot merge. Why?"
    A workflow marked as a **required** status check but filtered by `paths:` will
    not run on a pull request that touches none of those paths — and a required
    check that never arrives blocks the merge forever. Remove the filter from the
    `pull_request` trigger. See
    [Repository configuration § Required status checks](repository-configuration.md#required-status-checks).

??? question "I opened a pull request but nothing was deployed. Why?"
    A pull request **from a fork** runs with a read-only token and no secrets, so
    it cannot publish anything. The tests and the documentation build still run;
    there is just no deployment. See
    [GitHub Pages § Pull requests cannot deploy](pages.md#pull-requests-cannot-deploy).

??? question "The weekly evaluation stopped running by itself. What happened?"
    GitHub disables `schedule:` triggers in a repository with no activity for 60
    days. Re-enable the workflow from the Actions tab. See
    [GitHub Actions § Evaluating the bots](actions.md#evaluating-the-bots-and-storing-the-results).
