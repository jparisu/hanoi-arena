# Instalación y uso

Una vez que una librería está empaquetada ([Organización](organization.md)),
usarla está a un `pip install` de distancia. Hay dos caminos, y eliges según lo
que estés haciendo:

| Quiero… | Instala así | Al cambiar el código |
|---|---|---|
| 🧪 **usar** la librería (notebook, script) | [desde GitHub](#instalar-desde-github) | hay que reinstalar |
| 🔧 **desarrollar** la librería | [local editable, `-e`](#instalar-en-local) | el cambio se ve al instante |

---

## Instalar desde GitHub

!!! warning
    A la hora de instalar una librería en local, conviene usar entornos virtuales, sobre todo con librerías en desarrollo.
    Esto evita que nuestra librería pase a estar instalada en el sistema, o que se mezclen dependencias de distintas librerías.
    Lee [Instalar en local](#instalar-en-local) para más información.

`pip` puede instalar un paquete directamente desde un repositorio Git. Es la forma
más rápida de meter `hanoiarena` en un notebook mientras la librería todavía se
mueve:

```bash
pip install git+https://github.com/jparisu/hanoi-arena.git
```

Esto clona el repositorio entre bastidores, construye el paquete a partir de su
`pyproject.toml` y lo instala — exactamente como si viniera del Python Package
Index.

Puedes fijar una **rama**, etiqueta o commit concretos añadiendo `@<ref>`:

```bash
pip install git+https://github.com/jparisu/hanoi-arena.git@main
```

!!! tip "¿Por qué instalar desde GitHub?"
    Mientras una librería está en desarrollo activo y aún no se ha publicado en
    PyPI, instalar desde GitHub significa que todos obtienen siempre el código más
    reciente de una rama elegida, con un solo comando y sin pasos manuales. Encaja
    de forma natural con un flujo de trabajo basado en notebooks.

---

## Usarlo en un notebook

En un notebook de Colab, instala en una celda (el `!` inicial ejecuta un comando de
shell), luego importa y usa la librería:

```python
!pip install git+https://github.com/jparisu/hanoi-arena.git
```

```python
from hanoiarena.game import apply_move, legal_moves
from hanoiarena.levels import LEVELS, create_state

state = create_state(LEVELS[0])          # el nivel fácil: 3 postes y 4 discos
print(state.pegs)                        # ((4, 3, 2, 1), (), ())
print(legal_moves(state))                # [(0, 1), (0, 2)]

state = apply_move(state, (0, 2))
print(state.pegs, state.cost)            # ((4, 3, 2), (), (1,)) 1
```

Eso instala el **motor**: las reglas, los niveles y la evaluación. Los jugadores no
van dentro del paquete, porque viven en la carpeta `players/` del repositorio
([Organización](organization.md)). Para usarlos hace falta además un clon, y decirle
a `load_players` dónde está la lista:

```python
!git clone https://github.com/jparisu/hanoi-arena.git
```

```python
from hanoiarena.evaluation import play_game
from hanoiarena.manifest import load_players

registry = load_players("hanoi-arena/players/builtin/players.yaml")
print(registry.names())                  # ['random', 'greedy', 'recursive']

result = play_game(type(registry.get("greedy")), create_state(LEVELS[0]))
print(result.result, result.cost, result.optimal)   # solved 23 15
```

Sin argumentos, `load_players()` busca los jugadores al lado del código fuente. Eso
funciona en una [instalación editable](#instalar-en-local), y falla con
`Manifest not found` si solo has instalado el paquete.

!!! note "Reinicia el entorno de ejecución tras instalar"
    Si ya habías importado `hanoiarena` en un notebook y luego instalas una nueva
    versión, reinicia el entorno de ejecución (**Runtime → Restart**) para que se
    cargue el código nuevo. Python cachea los módulos importados durante toda la
    sesión.

---

## Instalar en local

Para desarrollar la librería en sí —en lugar de solo usarla— instálala **en
local** en un entorno virtual. Un entorno virtual es una instalación de Python
aislada para un proyecto, de modo que sus dependencias no choquen con nada más de
tu máquina:

```bash
python -m venv .venv          # crea el entorno
source .venv/bin/activate     # actívalo (Windows: .venv\Scripts\activate)
pip install -e ".[dev]"       # instalación editable, con el extra dev
```

Dos opciones hacen de esto una instalación de *desarrollo*:

- **`-e` (editable).** El paquete se instala como un enlace a tu código fuente, de
  modo que tus ediciones surten efecto de inmediato — sin reinstalar tras cada
  cambio.
- **`.[dev]`** instala el paquete *más* su extra `dev` (`pytest`, `ruff`, `mypy`), para que
  puedas ejecutar la suite enseguida (véase [Pruebas](testing.md)). Usa `.[docs]`
  para trabajar en la documentación en su lugar.

Esto es exactamente lo que hace el [workflow `tests.yml`](../github/actions.md#ejecutar-las-pruebas)
en CI, así que una ejecución verde en local significa una ejecución verde en
GitHub.

La instalación también deja el script de consola del proyecto en tu `PATH`,
gracias a `[project.scripts]` en `pyproject.toml`:

```bash
hanoi-evaluate --games 1
```

Evalúa a todos los jugadores del clon y escribe el resultado en
`results/leaderboard.json`, una carpeta que Git ignora.

---

**Siguiente:** [API](api.md) — cómo debería ser una interfaz pública limpia para la librería.

**También:** [Pruebas](testing.md)
