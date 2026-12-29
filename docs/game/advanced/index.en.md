# Advanced documentation

How Hanoi Arena is put together on the inside.

!!! info "This is optional"
    You do **not** need any of this section to write a bot — for that, go to
    [Upload a new bot](../upload-a-bot/index.md). Read it if you want to
    understand the machinery, fix a bug, or change the project itself.

---

## The whole path

```mermaid
flowchart LR
    CODE["📦 The code<br/>rules, players, registry"]
    EVAL["🏆 The evaluation<br/>plays the games"]
    JSON["📊 The scoreboard<br/>leaderboard.json"]
    WEB["🌐 The web page<br/>draws it"]

    CODE --> EVAL --> JSON --> WEB
    CODE --> WEB
```

<div class="grid cards" markdown>

- :material-download:{ .lg .middle } **[Getting started](getting-started.md)**

    ---

    Install the project, play from Python, test it and evaluate it.

- :material-file-tree:{ .lg .middle } **[Code structure](code-structure.md)**

    ---

    The repository tree and how the modules depend on each other.

- :material-trophy:{ .lg .middle } **[Evaluation](evaluation.md)**

    ---

    Which games are played, the limits, the score, and how it is published.

- :material-podium:{ .lg .middle } **[The scoreboard](scoreboard.md)**

    ---

    The results file, and how it is rendered.

- :material-web:{ .lg .middle } **[The web app](web.md)**

    ---

    The Pyodide page that runs the same Python in your browser.

- :material-api:{ .lg .middle } **[API reference](api.md)**

    ---

    Every public name of `hanoiarena`, generated from the source.

</div>
