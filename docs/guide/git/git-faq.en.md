# FAQ

Common questions and doubts about Git. Each answer links to the page where the
topic is covered in full.

??? question "I ran `git commit` and an editor full of text opened. What happened?"
    You committed without a message (`-m`), so Git opened your default editor to
    write one. Type a short message on the first line, save and close the editor.
    If it is **Vim** and you are stuck, press `Esc`, then type `:wq` and press
    Enter to save and quit. To avoid this, always commit with
    `git commit -m "your message"`.

??? question "What is a merge conflict and did I break something?"
    Nothing is broken. A conflict happens when two branches changed the **same
    lines** of a file and Git cannot decide which version to keep, so it asks
    you. Edit the file, remove the `<<<<<<<`, `=======`, `>>>>>>>` markers,
    leave the text you want, then `git add` and commit. The
    [Example](example.md#5-merge-the-branch-back-and-resolve-a-conflict) walks
    through one step by step.

??? question "I accidentally committed a file that should be ignored. Now what?"
    Add it to `.gitignore`, then stop tracking it with
    `git rm --cached <file>` and commit. The file stays on your disk but leaves
    the repository. See [Commands § .gitignore](commands.md#the-gitignore-file).

??? question "Is it safe to delete a branch after merging it?"
    Yes. Once a branch is merged, its commits live on in the target branch, so
    `git branch -d <branch>` only removes the pointer, not the history. See the
    [Example](example.md#5-merge-the-branch-back-and-resolve-a-conflict).
