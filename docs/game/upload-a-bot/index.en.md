# Upload a new bot

Everything you need to write a bot of your own and get it into the ranking.
It takes two pages.

---

## The path

```mermaid
flowchart LR
    R["📖 Rules"] --> P["🤖 You write<br/>your class"]
    P --> T["✅ You test it<br/>locally"]
    T --> PR["🔀 You open<br/>a PR"]
    PR --> M["🎉 It is merged"]
    M --> S["🏆 It appears in<br/>the ranking"]
```

<div class="grid cards" markdown>

- :material-code-braces:{ .lg .middle } **[1 · Player API](player-api.md)**

    ---

    The exact interface every bot implements, with a complete example that
    already works.

- :material-source-pull:{ .lg .middle } **[2 · Submit a player](submit-a-player.md)**

    ---

    The steps, the rules and the pull request that put it in the ranking.

</div>

---

## Before you start

| If you do not have… | Go to |
|---|---|
| the rules clear | [Game rules](../rules.md) |
| the package installed | [Getting started](../advanced/getting-started.md) |
| a grip on Git and pull requests | [Guide](../../guide/index.md) |

---

## Once it is merged

- [Evaluation](../advanced/evaluation.md) — how your bot is scored.
- [The scoreboard](../advanced/scoreboard.md) — where the result shows up.
