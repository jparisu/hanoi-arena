# Primeros pasos

Lo que puedes hacer con el proyecto en tu ordenador, de menos a más.

| Quiero… | Comando |
|---|---|
| 🔧 instalarlo | `pip install -e ".[dev]"` |
| 🎮 jugar una partida | desde Python, [abajo](#jugar-una-partida-desde-python) |
| ✅ ejecutar las pruebas | `pytest` |
| 🏆 evaluar los bots | `hanoi-evaluate` |
| 🌐 abrir la página web en local | [abajo](#ejecutar-la-pagina-web-en-local) |

!!! tip "¿Solo quieres jugar?"
    No hace falta instalar nada: la
    [página web](https://jparisu.github.io/hanoi-arena) ejecuta el mismo Python en
    tu navegador.

---

## Instalar la librería

Requiere Python 3.10 o superior.

```bash
git clone https://github.com/jparisu/hanoi-arena
cd hanoi-arena
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

En Windows, el entorno se activa con `.venv\Scripts\activate`.

---

## Jugar una partida desde Python

### Tú, movimiento a movimiento

```python
from hanoiarena.game import apply_move, is_solved, legal_moves, new_state

state = new_state([[2, 1], [], []])     # 3 postes, 2 discos
print(legal_moves(state))               # [(0, 1), (0, 2)]

for move in [(0, 1), (0, 2), (1, 2)]:
    state = apply_move(state, move)
    print(state.pegs, "coste:", state.cost)

print("Resuelta:", is_solved(state))    # Resuelta: True
```

Un movimiento ilegal lanza un `ValueError`, y `state` se queda como estaba.

### Un bot, de principio a fin

```python
from hanoiarena.game import apply_move, is_solved
from hanoiarena.levels import LEVELS, create_state
from hanoiarena.manifest import load_players

registry = load_players()               # lee los dos players.yaml
recursive = type(registry.get("recursive"))

for level in LEVELS:                    # easy, medium y hard
    bot = recursive.create(seed=0)      # un bot nuevo para cada partida
    state = create_state(level, seed=0)
    while not is_solved(state):
        state = apply_move(state, bot.choose_move(state))
    print(level.name, "coste:", state.cost)
```

Este bucle no controla el tiempo ni los errores del bot. Para eso está
[`play_game`][hanoiarena.evaluation.play_game], que juega con las reglas de la
evaluación y calcula la puntuación:

```python
from hanoiarena.evaluation import play_game
from hanoiarena.levels import LEVELS, create_state
from hanoiarena.manifest import load_players

greedy = type(load_players().get("greedy"))
result = play_game(greedy, create_state(LEVELS[0], seed=0))
print(result.result, result.cost, result.optimal, round(result.score, 1))
# solved 37 26 70.3
```

!!! note "`load_players` necesita el repositorio"
    Los bots están en la carpeta `players/`, fuera del paquete. Con la instalación
    `-e` de arriba funciona siempre. Si instalas solo el paquete, sin clonar el
    repositorio, tienes el juego pero no los bots.

---

## Ejecutar las pruebas

```bash
pytest
```

Comprueban las reglas, los niveles y el solucionador; que los bots de referencia
juegan bien; y que la evaluación sobrevive a bots que se cuelgan, fallan o hacen
trampas.

---

## Evaluar los bots en local

```bash
# Todos los bots, todos los niveles
hanoi-evaluate

# Solo tu bot, en un nivel
hanoi-evaluate --player my-bot --level hard
```

Los resultados se escriben en `results/leaderboard.json`, una carpeta que git ignora:
no puedes subirlos por error. En [La evaluación](evaluation.md) están los límites, la
puntuación y todas las opciones.

---

## Ejecutar la página web en local

Primero prepara los archivos y después sirve la carpeta `web/`:

```bash
python scripts/build_web.py           # crea web/py.zip y copia los resultados
python -m http.server -d web 8000     # abre http://localhost:8000
```

Si antes has ejecutado `hanoi-evaluate`, el marcador mostrará tus resultados.

!!! warning "Sírvela, no la abras con doble clic"
    Con `file://` el navegador bloquea las descargas y la página no carga. Usa
    siempre un servidor, aunque sea el de una línea de arriba.

!!! note "Necesita internet"
    Pyodide, el Python del navegador, se descarga de internet al abrir la página.

---

**Siguiente:** [API de jugador](../upload-a-bot/player-api.md) — escribe tu primer
bot.
