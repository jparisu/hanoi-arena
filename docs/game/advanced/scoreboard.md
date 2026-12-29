# El marcador

El marcador no es un programa. Es **un archivo JSON**, `leaderboard.json`, que escribe
la evaluación y lee la página web. Nada más los conecta: no hay base de datos ni
servidor.

---

## El camino que recorren los datos

```mermaid
flowchart LR
    A["🏆 hanoi-evaluate"] --> B["🌿 rama scores<br/>leaderboard.json"]
    B --> C["🔨 build_web.py"]
    C --> D["📄 GitHub Pages"]
    D --> E["🌐 scoreboard.js"]
```

| Paso | Qué pasa |
|---|---|
| 1 · **Se produce** | el workflow Evaluation ejecuta `hanoi-evaluate` y guarda el archivo en la rama [`scores`](https://github.com/jparisu/hanoi-arena/tree/scores) |
| 2 · **Se copia** | el workflow Pages descarga el archivo de esa rama, y `scripts/build_web.py` lo pone junto a la página. Si todavía no existe, avisa y sigue |
| 3 · **Se publica** | GitHub Pages sirve la página y el archivo |
| 4 · **Se dibuja** | `scoreboard.js` lo descarga y lo muestra |

!!! info "Por qué un archivo y no una base de datos"
    Una página estática no puede consultar una base de datos. Con un archivo no hay
    nada que mantener encendido, cada ejecución publicada queda en el historial de la
    rama `scores`, y cualquiera puede repetir una en su ordenador y comparar.

---

## Qué hay en el archivo

Siete claves, siempre presentes:

| Clave | Qué contiene |
|---|---|
| `generated_at` | cuándo se generó, en hora UTC: `"2026-12-28T13:14:42Z"` |
| `config` | los ajustes de la ejecución, suficientes para repetirla |
| `levels` | los niveles que se han jugado |
| `players` | quién es cada bot |
| `standings` | **la clasificación**: una fila por bot, ya ordenada |
| `level_results` | una fila por bot y nivel |
| `games` | una fila por partida |

Todos los tiempos están en **milisegundos**.

### `standings`: la clasificación

```json
{
  "rank": 1,
  "player": "recursive",
  "score": 56.605,
  "avg_move_ms": 0.015,
  "games": 56,
  "solved": 56,
  "failures": 0
}
```

| Campo | Significado |
|---|---|
| `rank` | puesto. Dos bots con la misma puntuación comparten puesto |
| `score` | puntuación total: la media de los tres niveles |
| `avg_move_ms` | tiempo por movimiento: la media de los tres niveles |
| `games`, `solved`, `failures` | partidas jugadas, resueltas y [falladas](evaluation.md#un-mal-bot-nunca-rompe-la-evaluacion) |

### `level_results`: bot y nivel

```json
{
  "player": "recursive",
  "level": "hard",
  "games": 50,
  "solved": 50,
  "failures": 0,
  "score": { "mean": 28.149, "std": 4.36, "min": 19.838, "max": 41.985 },
  "move_ms": { "mean": 0.012, "std": 0.002, "min": 0.01, "max": 0.016 }
}
```

`score` y `move_ms` llevan la media, la desviación típica, el mínimo y el máximo de las
partidas de ese nivel. `move_ms` es el tiempo por movimiento.

### `games`: cada partida

```json
{
  "player": "random",
  "level": "hard",
  "seed": 0,
  "result": "solved",
  "detail": "",
  "score": 0.07,
  "cost": 86814,
  "optimal": 61,
  "moves": 44475,
  "avg_move_ms": 0.01
}
```

| Campo | Significado |
|---|---|
| `seed` | la semilla: decide la salida en `hard` y se le da al bot |
| `result` | cómo terminó ([los valores posibles](evaluation.md#un-mal-bot-nunca-rompe-la-evaluacion)) |
| `detail` | si el bot falló, la explicación |
| `score` | puntuación de la partida, de 0 a 100 |
| `cost`, `optimal` | lo que ha pagado y el coste óptimo |
| `moves` | movimientos hechos |
| `avg_move_ms` | tiempo medio por movimiento. Es `null` si no llegó a responder |

??? info "El resto: `config`, `levels` y `players`"
    **`config`** — la primera semilla y los límites de tiempo.

    ```json
    { "seed": 0, "move_time_ms": 1000.0, "build_time_ms": 1000.0, "total_time_ms": 30000.0 }
    ```

    **`levels`** — una entrada por nivel.

    ```json
    { "name": "hard", "pegs": 4, "discs": 7, "start": "random", "games": 50 }
    ```

    **`players`** — nombre, icono, autores y descripción de cada bot. `origin` es
    `builtin` si es un bot de referencia y `custom` si se envió por pull request.

---

## Qué dibuja la página con esto

- la **clasificación**: la puntuación de cada nivel, la total y el tiempo por movimiento;
- tres **gráficos radiales** que comparan bots en cada nivel: puntuación, tiempo por
  movimiento y tiempo total de una partida (`moves` × `avg_move_ms`, de media). En el tiempo
  total, una partida sin resolver cuenta como el límite: 30 s;
- la **ficha** de cada bot: media, desviación, máximo y mínimo de cada nivel, y todas sus
  partidas. En `hard`, la semilla de una partida es un enlace para jugarla.

---

## Producir uno tú

```bash
hanoi-evaluate                           # escribe results/leaderboard.json
python scripts/build_web.py              # lo copia junto a la página
python -m http.server -d web 8000        # abre http://localhost:8000
```

`results/` está ignorada por git: tus pruebas no llegan al repositorio.

---

**Siguiente:** [La página web](web.md) — la página que lo muestra.
