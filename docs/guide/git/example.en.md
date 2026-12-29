# Example

This page ties the whole section together by **starting from scratch a minimal
version of a project like this one, `hanoi-arena`** — from an empty folder to a
repository pushed to GitHub, with a branch and a merge conflict along the way.

You can follow along in an empty folder and reproduce every step. Commands are
the lines starting with `$`; everything else is output. The hashes come from one
such run — yours will differ, because a hash is computed from the content, the
author and the timestamp.

!!! info "What you need"
    Git installed (`git --version` should print a version) and, for the last
    step, a GitHub account. Configure your identity once, so your commits are
    attributed to you:

    ```console
    $ git config --global user.name "Your Name"
    $ git config --global user.email "you@example.com"
    $ git config --global init.defaultBranch main
    ```

---

## What you are going to build

```mermaid
gitGraph
    commit id: "init"
    commit id: "README"
    branch rules-page
    checkout rules-page
    commit id: "rules"
    checkout main
    commit id: "edit README"
    checkout rules-page
    commit id: "edit the same line"
    checkout main
    merge rules-page id: "conflict → resolved"
```

Six steps: create the repository, make commits, branch, cause a conflict on
purpose, resolve it, and push it to GitHub.

---

## 1. Create the repository

Start in an empty folder and turn it into a Git repository:

```console
$ mkdir hanoi-arena
$ cd hanoi-arena
$ git init
Initialized empty Git repository in /home/user/hanoi-arena/.git/
```

Before adding anything, create a **`.gitignore`** so generated files never enter
the history (see [Commands § .gitignore](commands.md#the-gitignore-file)):

```console
$ printf '__pycache__/\n.venv/\nsite/\n' > .gitignore
```

---

## 2. Add files and make the first commit

Create a first file — the project's README:

```console
$ printf '# Hanoi Arena\n' > README.md
```

Check the state. Git sees two new files it is not yet tracking:

```console
$ git status
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
        .gitignore
        README.md

nothing added to commit but untracked files present (use "git add" to track)
```

Stage both files and record the first commit:

```console
$ git add .
$ git commit -m "Initial commit"
[main (root-commit) 83c6675] Initial commit
 2 files changed, 4 insertions(+)
 create mode 100644 .gitignore
 create mode 100644 README.md
```

Add a bit more to the README and make a second commit, so we have some history:

```console
$ printf '\nTowers of Hanoi for one player, with a player API.\n' >> README.md
$ git add README.md
$ git commit -m "docs: describe the project"
[main c0680d3] docs: describe the project
 1 file changed, 2 insertions(+)
```

---

## 3. Inspect the state

Three commands answer "where am I?":

```console
$ git log --oneline
c0680d3 docs: describe the project
83c6675 Initial commit

$ git status
On branch main
nothing to commit, working tree clean

$ git diff
```

`git log` shows the two commits, `git status` confirms there is nothing pending,
and `git diff` prints nothing because there are no uncommitted changes. This is
the clean starting point for new work.

---

## 4. Create a branch and work on it

New work goes on its own **branch**, not directly on `main`. Create one and
switch to it:

```console
$ git checkout -b rules-page
Switched to a new branch 'rules-page'
```

Add a page describing the game rules and commit it:

```console
$ printf '# Rules\n\nMove one disc at a time. A disc never rests on a smaller one.\n' > RULES.md
$ git add RULES.md
$ git commit -m "docs: add the game rules"
[rules-page fdd26a1] docs: add the game rules
 1 file changed, 3 insertions(+)
 create mode 100644 RULES.md
```

The `rules-page` branch is now one commit ahead of `main`. Nothing on `main`
changed — you can switch back and forth to confirm:

```console
$ git checkout main
Switched to branch 'main'
$ ls
README.md          # RULES.md is not here; it lives on the other branch

$ git checkout rules-page
Switched to branch 'rules-page'
```

---

## 5. Merge the branch back — and resolve a conflict

To make a conflict happen, let both branches change **the same line** of the
README.

On `main`, tweak the description line:

```console
$ git checkout main
$ printf '# Hanoi Arena\n\nTowers of Hanoi, with a ranking of bots.\n' > README.md
$ git commit -am "docs: mention the ranking"
[main 5c2e81e] docs: mention the ranking
 1 file changed, 1 insertion(+), 1 deletion(-)
```

On `rules-page`, change *the same line* differently:

```console
$ git checkout rules-page
$ printf '# Hanoi Arena\n\nTowers of Hanoi with 3 or 4 pegs, and a player API.\n' > README.md
$ git commit -am "docs: mention the pegs"
[rules-page 2ba766c] docs: mention the pegs
 1 file changed, 1 insertion(+), 1 deletion(-)
```

Now merge `rules-page` into `main`. Git cannot decide which wording wins:

```console
$ git checkout main
$ git merge rules-page
Auto-merging README.md
CONFLICT (content): Merge conflict in README.md
Automatic merge failed; fix conflicts and then commit the result.
```

Open `README.md`. Git has marked the conflicting region:

```text
# Hanoi Arena

<<<<<<< HEAD
Towers of Hanoi, with a ranking of bots.
=======
Towers of Hanoi with 3 or 4 pegs, and a player API.
>>>>>>> rules-page
```

- Everything between `<<<<<<< HEAD` and `=======` is **your** version (`main`).
- Everything between `=======` and `>>>>>>> rules-page` is the **incoming**
  version.

**Resolve** it by editing the file into the final text you want and deleting all
three marker lines:

```text
# Hanoi Arena

Towers of Hanoi with 3 or 4 pegs, a player API and a ranking of bots.
```

Then stage the resolved file and complete the merge:

```console
$ git add README.md
$ git commit -m "Merge rules-page into main"
[main 4176cbc] Merge rules-page into main
```

The history now shows both lines of work joined by a **merge commit**:

```console
$ git log --oneline --graph
*   4176cbc Merge rules-page into main
|\
| * 2ba766c docs: mention the pegs
| * fdd26a1 docs: add the game rules
* | 5c2e81e docs: mention the ranking
|/
* c0680d3 docs: describe the project
* 83c6675 Initial commit
```

The `rules-page` branch has served its purpose and can be deleted:

```console
$ git branch -d rules-page
Deleted branch rules-page (was 2ba766c).
```

---

## 6. Connect a remote and push

So far everything lives on your machine. To share it, create an empty repository
on GitHub (see the [GitHub section](../github/first-steps.md)), then connect it
as the remote **`origin`** and push:

```console
$ git remote add origin https://github.com/<your-user>/hanoi-arena.git
$ git push -u origin main
Enumerating objects: 19, done.
Writing objects: 100% (19/19), done.
To https://github.com/<your-user>/hanoi-arena.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

The `-u` flag links your local `main` to `origin/main`, so from now on a plain
`git push` and `git pull` are enough.

---

## Recap

In one short session you have used every core idea of this section:

- **`init`** to create a repository and **`.gitignore`** to keep it clean,
- **`add`** and **`commit`** to record snapshots,
- **`status`**, **`log`** and **`diff`** to inspect state,
- **`branch`** / **`checkout`** to work in isolation,
- **`merge`** — including **resolving a conflict** — to bring work together,
- **`remote`** and **`push`** to share it with the world.

This is exactly the loop you will repeat, over and over, for the rest of the
project. The next step is doing it *as a team*, which is what the
[GitHub section](../github/index.md) is about.
