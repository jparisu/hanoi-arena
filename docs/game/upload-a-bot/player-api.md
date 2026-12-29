# API de jugador

Un bot es **una clase de Python** que hereda de `Player`. Recibe el estado de la
partida y devuelve un movimiento. Esta página explica qué recibe, qué debe devolver
y qué límites tiene.

---

## Empieza copiando esto

Un bot completo que ya funciona: juega un movimiento legal al azar. Guárdalo como
`my_bot.py`:

```python
import random

from hanoiarena.game import Move, State, legal_moves
from hanoiarena.player import Player


class MyBot(Player):
    @classmethod
    def get_name(cls) -> str:
        return "my-bot"

    @classmethod
    def get_authors(cls) -> list[str]:
        return ["your-github-user"]

    @classmethod
    def get_description(cls) -> str:
        return "Plays a random legal move."

    @classmethod
    def get_icon(cls) -> str:
        return "🍀"

    def choose_move(self, state: State) -> Move:
        return random.choice(legal_moves(state))
```

Para hacer el tuyo, cambia los datos y escribe tu estrategia en `choose_move`.

### Pruébalo

Crea otro archivo al lado, `try_bot.py`, y ejecútalo con `python try_bot.py`:

```python
from my_bot import MyBot

from hanoiarena.evaluation import play_game
from hanoiarena.levels import LEVELS, create_state

for level in LEVELS:
    result = play_game(MyBot, create_state(level, seed=0))
    print(level.name, result.result, result.score, result.detail)
```

`play_game` juega con las mismas reglas y los mismos límites que la evaluación
oficial. Si tu bot falla, `result.result` dice qué ha pasado y `result.detail`, por
qué.

---

## Los métodos

Hay cinco métodos obligatorios, que dicen **quién eres** y **juegan**, y uno
opcional:

| Método | Devuelve | Qué es |
|---|---|---|
| `get_name()` | `str` | tu nombre, **único** entre todos los bots, sin distinguir mayúsculas |
| `get_authors()` | `list[str]` | lista no vacía de autores; basta con el usuario de GitHub |
| `get_description()` | `str` | una o dos frases sobre tu *estrategia* |
| `get_icon()` | `str` | **un** emoji, que se muestra junto a tu nombre |
| `choose_move(state)` | `tuple[int, int]` | el movimiento: `(poste de origen, poste de destino)` |
| `create(seed)` | tu bot | *opcional*: construye el bot para una partida |

!!! note "Python no te deja olvidarte de ninguno"
    Los cinco obligatorios son abstractos. Si falta uno, Python lo dice al crear el
    bot, con un mensaje como este:

    ```text
    TypeError: Can't instantiate abstract class MyBot without an
               implementation for abstract method 'get_name'
    ```

---

## Lo que recibes: `state`

Un objeto [`State`][hanoiarena.game.State] con **toda** la información de la
partida:

| Campo | Tipo | Qué es |
|---|---|---|
| `state.pegs` | tupla de tuplas | los discos de cada poste, **de abajo arriba** |
| `state.target` | `int` | el poste donde debe acabar la torre |
| `state.cost` | `int` | lo que has pagado hasta ahora: mover un disco cuesta su tamaño |
| `state.moves` | `int` | los movimientos que has hecho |
| `state.discs` | `int` | cuántos discos hay |

```python
from hanoiarena.game import new_state

state = new_state([[4, 3], [1], [2], []])

len(state.pegs)      # 4: cuántos postes hay
state.pegs[0]        # (4, 3): el disco 4 abajo y el 3 encima
state.pegs[0][-1]    # 3: el disco de arriba, el único que se puede mover
state.pegs[3]        # (): un poste vacío
state.target         # 3: el último poste
```

El estado es **inmutable**: no se puede modificar por error. Para explorar qué
pasaría, usa `apply_move`, que devuelve un estado nuevo.

Nunca recibes una partida ya resuelta.

---

## Lo que devuelves: el movimiento

Una tupla de dos enteros, `(poste de origen, poste de destino)`:

```python
return (0, 2)        # el disco de arriba del poste 0 pasa al poste 2
```

Es legal si los dos postes existen y son distintos, el de origen no está vacío, y el
de destino está vacío o su disco de arriba es **mayor**. Quien lo decide es
`hanoiarena.game.is_legal`. Un movimiento ilegal termina la partida sin resolver.

---

## Funciones que puedes usar

Están en `hanoiarena.game`. No hace falta que las vuelvas a escribir:

| Función | Para qué |
|---|---|
| `legal_moves(state)` | la lista de movimientos legales |
| `is_legal(state, move)` | comprobar un movimiento |
| `move_cost(state, move)` | cuánto cuesta un movimiento |
| `apply_move(state, move)` | el estado **nuevo** después de mover, con su coste sumado |
| `is_solved(state)` | `True` si la torre está completa en el objetivo |

`hanoiarena.levels` también está permitido: sirve para generar partidas de prueba.

!!! danger "Lo que no puedes importar"
    `hanoiarena.solver`, `hanoiarena.evaluation` ni nada de `players`. El
    solucionador ya sabe la respuesta, y los otros bots son el trabajo de otra
    persona. Una comprobación automática lo rechaza. Tu archivo de pruebas sí puede
    usar `hanoiarena.evaluation`; el del bot, no.

---

## Una partida, un bot

La evaluación llama a `create(seed)` una vez por partida, y esa misma instancia
juega **la partida entera**. Por eso puedes planificar en el primer movimiento y
guardar el plan en `self`. Al terminar la partida, la
instancia desaparece: no se puede pasar nada a la siguiente.

Por defecto, `create(seed)` hace `cls()` e ignora la semilla. Sobrescríbelo si tu bot
usa azar o necesita parámetros:

```python
def __init__(self, seed: int) -> None:
    self._random = random.Random(seed)

@classmethod
def create(cls, seed: int) -> Player:
    return cls(seed)
```

Con la semilla, la misma partida sale igual dos veces, y puedes repetir un fallo
para entenderlo.

---

## Los límites

| Límite | Valor | Qué cubre |
|---|---|---|
| Por movimiento | **1 s** | cada llamada a `choose_move`, también la primera |
| Construcción | **1 s** | `create(seed)` |
| Total | **30 s** | la partida entera |

!!! warning "Deja margen"
    El tiempo oficial se mide en los servidores de GitHub, que suelen ser más lentos
    y más variables que tu portátil. Un bot que en tu máquina tarda 0,9 s por
    movimiento está en peligro.

### Cómo puede terminar una partida { #resultados }

| `result` | Qué ha pasado | ¿Es un fallo? |
|---|---|---|
| `solved` | la has resuelto | no |
| `move_timeout` | un movimiento ha tardado demasiado | **sí** |
| `total_timeout` | la partida entera ha tardado demasiado | no: solo es una mala estrategia |
| `illegal_move` | has devuelto algo que no es un movimiento legal | **sí** |
| `error` | `choose_move` ha lanzado una excepción, o el proceso ha muerto | **sí** |
| `build_timeout` | `create` ha tardado demasiado | **sí** |
| `build_error` | `create` ha lanzado una excepción | **sí** |

Solo `solved` da puntos. Los demás valen 0 en **esa** partida, y la evaluación
sigue. Un bot con fallos no se fusiona; uno que no resuelve todas las partidas, sí.

---

## Errores habituales

| Error | Qué ocurre | Solución |
|---|---|---|
| Guardar **estados** visitados | el coste cambia y nunca se repiten: la búsqueda no termina | guarda `state.pegs` ([por qué](../rules.md#recuerda-posiciones)) |
| Dar vueltas entre las mismas posiciones | `total_timeout` | recuerda dónde has estado, o planifica |
| Volver a planificar en cada movimiento | `total_timeout`: 200 movimientos de 0,2 s ya son 40 s | planifica una vez y guarda el plan |
| Probar solo el nivel **easy** | falla con 4 postes o con salida aleatoria | prueba los tres niveles, como `try_bot.py` |
| Leer `state.pegs[i][-1]` de un poste vacío | `IndexError`, es decir, `error` | comprueba antes que no está vacío |
| Intentar resolver la partida en `create` | ahí solo recibes la semilla, no la partida | hazlo en el primer `choose_move` |

---

**Siguiente:** [Enviar un jugador](submit-a-player.md) — las normas y el pull
request, paso a paso.
