# Documentación avanzada

Cómo está montado Hanoi Arena por dentro.

!!! info "Esto es opcional"
    **No** necesitas nada de esta sección para escribir un bot — para eso ve a
    [Subir un bot nuevo](../upload-a-bot/index.md). Léela si quieres entender la
    maquinaria, arreglar un error o cambiar el proyecto en sí.

---

## El recorrido completo

```mermaid
flowchart LR
    CODE["📦 El código<br/>reglas, jugadores, registro"]
    EVAL["🏆 La evaluación<br/>juega las partidas"]
    JSON["📊 El marcador<br/>leaderboard.json"]
    WEB["🌐 La web<br/>lo dibuja"]

    CODE --> EVAL --> JSON --> WEB
    CODE --> WEB
```

<div class="grid cards" markdown>

- :material-download:{ .lg .middle } **[Primeros pasos](getting-started.md)**

    ---

    Instalar el proyecto, jugar desde Python, probarlo y evaluarlo.

- :material-file-tree:{ .lg .middle } **[Estructura del código](code-structure.md)**

    ---

    El árbol del repositorio y cómo dependen unos módulos de otros.

- :material-trophy:{ .lg .middle } **[La evaluación](evaluation.md)**

    ---

    Qué partidas se juegan, los límites, la puntuación y cómo se publica.

- :material-podium:{ .lg .middle } **[El marcador](scoreboard.md)**

    ---

    El archivo de resultados y cómo se renderiza.

- :material-web:{ .lg .middle } **[La página web](web.md)**

    ---

    La página Pyodide que ejecuta el mismo Python en tu navegador.

- :material-api:{ .lg .middle } **[Referencia de la API](api.md)**

    ---

    Todos los nombres públicos de `hanoiarena`, generados desde el código fuente.

</div>
