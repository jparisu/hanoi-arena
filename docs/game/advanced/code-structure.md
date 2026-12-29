# Estructura del código

El repositorio tiene **siete sitios donde mirar**. Todo lo demás cuelga de ellos.

```text
hanoi-arena/
├── src/hanoiarena/    el paquete: reglas, niveles, API de jugador, evaluación
├── players/           un archivo .py por bot
│   ├── builtin/       los tres bots de referencia
│   └── custom/        los bots enviados por pull request
├── web/               la página web (Pyodide y un poco de JavaScript)
├── scripts/           build_web.py, que prepara la página
├── docs/              esta documentación (MkDocs + Material)
├── tests/             las pruebas (pytest)
└── .github/           las acciones automáticas y las plantillas
```

Los resultados **no** están en `main`: viven en la rama
[`scores`](evaluation.md#como-se-publica), que solo contiene puntuaciones.

---

## El paquete, por dentro

| Módulo | Qué hace |
|---|---|
| `game.py` | el estado y las reglas: `State`, `legal_moves`, `apply_move`, `is_solved` |
| `levels.py` | los niveles, y cómo se genera la partida de cada uno |
| `player.py` | la clase abstracta `Player`, [la API que implementan los bots](../upload-a-bot/player-api.md) |
| `manifest.py` | lee los `players.yaml` y carga los bots que admiten |
| `registry.py` | el catálogo de bots cargados; rechaza nombres repetidos |
| `solver.py` | la solución exacta. Solo sirve para puntuar y dar pistas: **los bots no pueden usarla** |
| `evaluation.py` | juega las partidas con límites, puntúa y escribe los resultados |

---

## Los bots de referencia

| Bot | Estrategia | Para qué está |
|---|---|---|
| 🎲 `random` | un movimiento legal al azar | el mínimo que hay que superar |
| 🐿️ `greedy` | mira un movimiento por delante y evita posiciones repetidas | una heurística ingenua: sirve en partidas pequeñas |
| 🪆 `recursive` | la recursión de los libros, como si solo hubiera 3 postes | perfecto con 3 postes, derrochador con 4 |

A propósito, **no hay ningún bot perfecto**. Jugar bien con 4 postes es el
[reto abierto](../rules.md#como-de-grande-es-el-juego).

---

## Cómo encajan las piezas

```mermaid
flowchart TB
    game["game.py<br/>reglas"] --> levels["levels.py<br/>niveles"]
    game --> players["players/*/*.py<br/>los bots"]
    abc["player.py<br/>clase abstracta Player"] --> players
    game --> solver["solver.py<br/>coste óptimo"]
    players --> loader["manifest.py + registry.py"]
    levels --> evaluation["evaluation.py"]
    loader --> evaluation
    solver --> evaluation
    evaluation --> json["leaderboard.json"]
    loader --> glue["webglue.py"]
    levels --> glue
    solver --> glue
    glue --> browser["el navegador, con Pyodide"]
    json --> browser
```

---

## Cuatro decisiones de diseño

| Decisión | Por qué |
|---|---|
| **El estado lo contiene todo y es inmutable** | un bot recibe un único objeto, y puede explorar futuros a partir de él sin estropear la partida real |
| **Los límites de tiempo viven en la evaluación**, no en el juego ni en el bot | el contrato de un bot sigue siendo un solo método, y una persona puede jugar con otro límite o sin ninguno |
| **El solucionador está separado de los bots** | puntuar exige conocer el coste óptimo, pero encontrarlo es el ejercicio. Una prueba comprueba que ningún bot enviado lo importa |
| **Los bots se admiten en un manifiesto explícito**, no se busca en la carpeta | quien revisa ve en un solo diff el archivo y la entrada que lo admite, y no se ejecuta código de nadie solo por estar ahí |

---

**Siguiente:** [La evaluación](evaluation.md) — qué partidas se juegan, con qué
límites y cómo se puntúan.
