# Subir un bot nuevo

Todo lo que necesitas para escribir un bot propio y meterlo en la clasificación.
Son dos páginas.

---

## El recorrido

```mermaid
flowchart LR
    R["📖 Reglas"] --> P["🤖 Escribes<br/>tu clase"]
    P --> T["✅ Lo pruebas<br/>en local"]
    T --> PR["🔀 Abres<br/>un PR"]
    PR --> M["🎉 Se fusiona"]
    M --> S["🏆 Aparece en<br/>la clasificación"]
```

<div class="grid cards" markdown>

- :material-code-braces:{ .lg .middle } **[1 · API de jugador](player-api.md)**

    ---

    La interfaz exacta que implementa cada bot, con un ejemplo completo que ya
    funciona.

- :material-source-pull:{ .lg .middle } **[2 · Enviar un jugador](submit-a-player.md)**

    ---

    Los pasos, las normas y el pull request que lo mete en la clasificación.

</div>

---

## Antes de empezar

| Si no tienes… | Ve a |
|---|---|
| claras las reglas | [Reglas del juego](../rules.md) |
| el paquete instalado | [Primeros pasos](../advanced/getting-started.md) |
| soltura con Git y los pull requests | [Guía](../../guide/index.md) |

---

## Cuando esté fusionado

- [La evaluación](../advanced/evaluation.md) — cómo se puntúa tu bot.
- [El marcador](../advanced/scoreboard.md) — dónde aparece el resultado.
