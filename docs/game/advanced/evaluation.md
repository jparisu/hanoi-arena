# La evaluación

La evaluación hace que **todos los bots jueguen las mismas partidas**, los puntúa y
escribe un archivo que la [página web](web.md) muestra como clasificación.

```mermaid
flowchart LR
    R["🤖 Todos<br/>los bots"] --> G["🎮 Las mismas<br/>partidas"]
    G --> S["📏 Puntuación<br/>y tiempo"]
    S --> J["📊 leaderboard.json"]
```

La puedes ejecutar tú con `hanoi-evaluate`, y GitHub la ejecuta sola cada semana y
cada vez que se fusiona un cambio.

---

## Las partidas

| Nivel | Postes | Discos | Salida | Partidas |
|---|---|---|---|---|
| `easy` | 3 | 4 | la torre completa | 3 |
| `medium` | 4 | 6 | la torre completa | 3 |
| `hard` | 4 | 7 | aleatoria | 50 |

En `easy` y `medium` la salida es siempre la misma, y bastan pocas partidas. En `hard`,
una **semilla** decide cada salida. Todos los bots reciben las mismas, y cambian en cada
evaluación oficial.

---

## Los límites

| Límite | Por defecto | Qué cubre |
|---|---|---|
| Por movimiento | 1 s | cada llamada a `choose_move`, también la primera |
| Construcción | 1 s | `create(seed)` |
| Total | 30 s | la partida entera |

Pasarse de cualquiera termina **esa** partida con un 0. Las personas tienen
[otros límites](web.md#el-tiempo), que pueden cambiar.

!!! warning "El tiempo oficial se mide en GitHub"
    Sus servidores suelen ser más lentos y más variables que un portátil. Un bot que
    va justo en tu máquina puede agotar el tiempo allí.

---

## Un mal bot nunca rompe la evaluación

Un bot puede colgarse, fallar o devolver cualquier cosa. Su partida termina, se anota
el motivo y la evaluación continúa:

| Resultado | Qué ha pasado |
|---|---|
| `solved` | la partida está resuelta: es el único que da puntos |
| `move_timeout` | un movimiento ha tardado demasiado |
| `total_timeout` | la partida entera ha tardado demasiado |
| `illegal_move` | el bot ha devuelto algo que no es un movimiento legal |
| `error` | `choose_move` ha lanzado una excepción, o el proceso ha muerto |
| `build_timeout` | `create` ha tardado demasiado |
| `build_error` | `create` ha lanzado una excepción |

Todos menos `solved` y `total_timeout` son **fallos**. `total_timeout` no lo es: el bot
juega mal, pero respeta las reglas.

??? info "Cómo se detiene a un bot que se cuelga"
    Cada partida se juega en **su propio proceso**. Python no puede parar un hilo que
    no responde, pero sí puede matar un proceso.

    El proceso del bot apunta qué está haciendo y desde cuándo en una memoria
    compartida, y el proceso principal la vigila. En cuanto se pasa un límite, lo
    mata. Un bot colgado cuesta algo más de un segundo, no la partida entera.

    Es un proceso por partida, y no por movimiento, para que el bot pueda recordar su
    plan de un movimiento al siguiente.

    Windows no tiene el mecanismo que se usa (`fork`). Allí las partidas se juegan en
    el proceso principal: un movimiento lento también termina la partida, pero un
    bucle infinito bloquea el programa. Se para con Ctrl+C.

---

## Cómo se puntúa

Se calcula en tres pasos:

1. **Cada partida** vale `100 × coste óptimo / coste pagado`, o 0 si no se resuelve.
2. **Cada nivel** vale la media de sus partidas.
3. **El bot** vale la media de sus tres niveles. Todos cuentan lo mismo.

La clasificación ordena **solo** por esa puntuación. Dos bots con la misma comparten
puesto: después de dos primeros viene un tercero.

El **tiempo por movimiento** es el segundo criterio. Se publica al lado, pero nunca
cambia el orden ni deshace un empate: depende demasiado del servidor.

### Los bots de referencia

Puntuación por nivel con los valores por defecto (`--seed 0`):

| Nivel | 🎲 `random` | 🐿️ `greedy` | 🪆 `recursive` |
|---|---|---|---|
| `easy` | 3,4 | 70,3 | **100** |
| `medium` | 0,5 | 0,8 | 41,7 |
| `hard` | 0,2 | 0,2 | 28,1 |
| **Total** | **1,4** | **23,8** | **56,6** |

La tabla enseña dónde hay margen: con 3 postes no se puede mejorar a `recursive`, y
con 4 postes está casi todo por hacer.

---

## Ejecutarla

```bash
# Todos los bots, los tres niveles
hanoi-evaluate

# Tu bot contra una referencia, solo en dos niveles
hanoi-evaluate --player my-bot --player recursive --level medium --level hard

# Otras salidas aleatorias, para no ajustar el bot a unas pocas
hanoi-evaluate --player my-bot --level hard --seed 100 --games 10
```

| Opción | Por defecto | Significado |
|--------|-------------|-------------|
| `--out` | `results/leaderboard.json` | el archivo que se escribe |
| `--player` | todos | evalúa solo este bot; se puede repetir |
| `--level` | los tres | juega solo este nivel; se puede repetir |
| `--games` | 3, 3 y 50 | partidas en cada nivel |
| `--seed` | `0` | primera semilla de las salidas aleatorias |
| `--move-time` | `1.0` | segundos para cada movimiento |
| `--build-time` | `1.0` | segundos para construir el bot |
| `--total-time` | `30.0` | segundos para la partida entera |
| `--no-subprocess` | desactivado | juega en el mismo proceso: más rápido, pero un bot que no responde lo bloquea |
| `--builtin-manifest` | `players/builtin/players.yaml` | el manifiesto de los bots de referencia |
| `--custom-manifest` | `players/custom/players.yaml` | el manifiesto de los bots enviados |

`hanoi-evaluate --help` muestra esta misma lista. El archivo de salida se
**sobrescribe** en cada ejecución.

---

## Cómo se publica { #como-se-publica }

```mermaid
flowchart LR
    M["🔀 Cambio fusionado<br/>en main"] --> E["⚙️ Evaluation"]
    C["📅 Cada lunes"] --> E
    H["🖱️ A mano"] --> E
    E -->|"leaderboard.json"| S["🌿 Rama scores"]
    S --> P["⚙️ Pages"]
    P --> W["🌐 El marcador"]
```

1. El workflow [**Evaluation**](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/evaluation.yml)
   se ejecuta en cada push a `main`, es decir, cada vez que se fusiona un pull
   request; también cada lunes y cuando alguien lo lanza a mano.
2. Guarda `leaderboard.json` en la rama
   [`scores`](https://github.com/jparisu/hanoi-arena/tree/scores), que solo contiene
   puntuaciones. La rama `main` nunca contiene resultados.
3. Cuando termina bien, el workflow **Pages** publica la web con el archivo de esa
   rama.

!!! info "Por qué una rama aparte"
    `main` está protegida: nadie escribe en ella sin un pull request, tampoco una
    acción automática. Con una rama solo para las puntuaciones, la acción puede
    publicar sin saltarse esa norma, y el historial de resultados no se mezcla con el
    del código.

    Además, el trabajo que ejecuta los bots **no puede escribir** en el repositorio.
    Escribe otro distinto, que nunca ejecuta código de los bots.

---

**Siguiente:** [El marcador](scoreboard.md) — qué contiene `leaderboard.json`, campo
a campo.
