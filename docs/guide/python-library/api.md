# API

La **API** (interfaz de programación) de una librería es su *cara pública*: los
objetos, funciones y métodos que quien la usa debe tocar. Todo lo demás es un
detalle de implementación que eres libre de cambiar. Diseñar bien esa *cara* es
lo que separa una librería que da gusto usar de otra con la que se pelea.

!!! tip "La parte que ya existe"
    Todo lo que viene abajo está ilustrado con código real y en producción. La
    página de [API de jugador](../../game/upload-a-bot/player-api.md) es el contrato
    público actual de `hanoiarena`. Lee esta página para el *porqué* de una API, y
    aquella para el *qué* ofrece hoy la librería.

---

## Qué es aquí una API

Piensa en una librería como algo con dos caras:

```mermaid
flowchart LR
    U["👤 Quien la usa"] --> API["🚪 API pública<br/>Player · game · Registry"]
    API --> INT["🔧 Interioridades<br/>manifest · solver · evaluation"]

    style API stroke-width:3px
```

| | API pública | Interioridades |
|---|---|---|
| Quién la toca | cualquiera que importe tu paquete | solo tú |
| Puedes cambiarla | no sin romper a alguien | cuando quieras |
| Cómo se marca | en `__all__`, documentada | con `_guion_bajo` delante |

El valor de la distinción es la libertad: mientras la API pública mantenga su
forma, puedes refactorizar todo lo que hay detrás sin romperle nada a nadie. El
primer trabajo del diseño de una API es, por tanto, **decidir qué es público** y
dejar esa frontera a la vista.

En Python, la frontera se dibuja por convención y con `__all__`:

- Los nombres con guion bajo delante (`_helper`, `_Cache`) son **privados** — una
  señal de que nadie debería depender de ellos.
- La lista `__all__` de un módulo nombra sus objetos **públicos**. Documenta la
  superficie prevista y controla qué trae `from hanoiarena import *`.

Así lo hace `hanoiarena`, con su API pública declarada explícitamente en
`__init__.py`:

```python
# src/hanoiarena/__init__.py
from . import game, levels
from .game import Move, State
from .player import Player
from .registry import REGISTRY, Registry

__all__ = ["game", "levels", "Move", "State", "Player", "Registry", "REGISTRY", "__version__"]
__version__ = "0.1.0"
```

Ocho nombres. Quien la use escribe `from hanoiarena import Player` y nunca tiene
que saber en qué módulo vive — ni que la evaluación, justo al lado, lanza un proceso
por partida y lo vigila a través de memoria compartida, detalles sobre los que no se
le promete nada.

---

## Diseñar una API buena

Cinco principios hacen que una interfaz sea predecible y agradable:

| Principio | Qué significa en la práctica |
|---|---|
| **Consistencia** | las cosas parecidas se parecen. En `hanoiarena.game`, las funciones que consultan o avanzan una partida reciben todas el estado como primer argumento y ninguna lo modifica: en cuanto has llamado a una, puedes predecir el resto |
| **Firmas pequeñas** | pocos parámetros, valores por defecto sensatos, ninguna sorpresa |
| **Nombres con significado** | `legal_moves`, `is_solved`, `move_cost` dicen lo que son. Evita abreviaturas que solo entiende quien las escribió |
| **Anotaciones de tipo** | documentan la interfaz, habilitan el autocompletado y cazan errores antes de ejecutar. Añade `py.typed` para que quien te use se beneficie |
| **Docstrings** | cada objeto público dice qué hace, qué recibe y qué devuelve |

```python
def new_state(
    pegs: Sequence[Sequence[int]],
    *,
    target: int | None = None,
) -> State:
    """Build a validated starting state.

    Args:
        pegs: the discs of each peg, from bottom to top.
        target: peg where the tower must end; the last one by default.

    Returns:
        A state with nothing spent yet.

    Raises:
        ValueError: if the number of pegs is not supported, the discs are not
            exactly ``1..n``, a disc rests on a smaller one, or any other value
            is out of range.
    """
```

Las anotaciones y el docstring juntos le dicen a quien lo lea todo lo que
necesita para llamar a `new_state` correctamente, sin leer su cuerpo.

---

## Diseñar una API que otros implementan

Algunas librerías las llaman sus usuarios. Otras las **implementan** ellos: la
librería define una forma y quien la usa aporta el código que la rellena. Una
arena de juego es del segundo tipo — alguien de fuera escribe una clase y la
librería la ejecuta.

```mermaid
flowchart LR
    subgraph N["Librería normal"]
        direction LR
        U1["👤 Tú"] -->|"llamas"| L1["📦 Librería"]
    end
    subgraph P["Librería que se implementa"]
        direction LR
        L2["📦 Librería"] -->|"te llama"| U2["👤 Tu clase"]
    end
```

Eso invierte el problema de diseño, y tres decisiones cargan con casi todo el
peso:

| Decisión | Porque quien llama necesita… |
|---|---|
| **clase base abstracta** | que Python rechace una implementación incompleta, en el momento del fallo |
| **identidad en métodos de clase** | poder etiquetar un jugador **sin construirlo** |
| **fábrica `create(seed)`** | una única vía de construcción, igual para todos |

### Una clase base abstracta es un contrato que Python impone

```python
from abc import ABC, abstractmethod

class Player(ABC):
    @classmethod
    @abstractmethod
    def get_name(cls) -> str: ...

    @abstractmethod
    def choose_move(self, state: State) -> Move: ...
```

Heredar de `ABC` y marcar métodos con `@abstractmethod` hace que el propio Python
se niegue a construir una implementación incompleta:

```text
TypeError: Can't instantiate abstract class MyBot without an
           implementation for abstract method 'get_name'
```

Ese error llega en el momento del fallo y con el nombre del método que falta
dentro. Un `NotImplementedError` lanzado desde un método base llegaría más tarde,
desde otro sitio, en mitad de una evaluación.

### Mantén el contrato tan pequeño como permita el trabajo

`Player` pide cuatro accesores de identidad y **un** método de juego. No hay,
deliberadamente, ni `on_game_start`, ni historial de jugadas, ni temporizador, ni un
argumento para el nivel o el coste. Todo lo que un bot puede necesitar saber de la
partida —los discos, el objetivo, lo que cuesta mover, lo gastado y los movimientos
que quedan— viaja en un único objeto, el estado. Así, el día que el juego tenga un
dato más, se añade un campo y ningún bot deja de funcionar.

Cada parámetro de una interfaz es una cosa más que alguien de fuera puede
malinterpretar, y una cosa más que nunca podrás quitar. Las preocupaciones que
pertenecen a *quien llama* —el límite de tiempo, qué partidas se juegan, cómo se
puntúan— se quedan en quien llama. Lo que sí forma parte del contrato, y conviene
escribirlo, es cuánto vive el objeto: aquí la misma instancia juega la partida
entera, de modo que un bot puede planificar una vez y recordar su plan.

### Pon la identidad en métodos de clase y la construcción tras una fábrica

```python
@classmethod
def get_name(cls) -> str: ...

@classmethod
def create(cls, seed: int) -> Player:
    return cls()
```

Las dos elecciones existen por lo que necesita *quien llama*:

- **La identidad como método de clase** permite a la evaluación, a la documentación y
  a la página web etiquetar a un jugador **sin construir uno**. Crear un objeto solo
  para preguntarle su nombre es un coste sorprendente y un modo de fallo
  sorprendente.
- **Una fábrica `create(seed)`** le da a quien llama una única vía de
  construcción uniforme. La alternativa —un parámetro `seed` en cada `__init__`—
  mete una preocupación de la evaluación en la firma que tiene que escribir cada autor,
  y obliga a quien llama a inspeccionar firmas para averiguar qué clase acepta
  qué. La implementación por defecto ignora la semilla, así que un bot
  determinista no escribe nada.

### Descubrimiento: una lista explícita gana a un escaneo de carpeta

`hanoiarena` encuentra jugadores mediante listas editadas a mano. Hay dos, una para
los jugadores de referencia (`players/builtin/players.yaml`) y otra para los que
llegan por pull request (`players/custom/players.yaml`). Así un bot nuevo nunca toca
la primera:

```yaml
players:
  - file: random.py
    class: Random

  - file: greedy.py
    class: Greedy
```

Escanear `players/*.py` habría sido escribir menos. También habría significado
**ejecutar el código de nivel superior de un desconocido solo para descubrirlo**,
y habría ocultado qué se está admitiendo. Con un manifiesto, quien revisa ve el
archivo nuevo y la única línea que lo admite en un mismo diff — la frontera de
confianza es la revisión, y la revisión es visible.

Fíjate también en lo que el manifiesto *no* contiene: el nombre, los autores y la
descripción del jugador. Eso viene de la clase, porque duplicarlo aquí daría dos
fuentes de verdad y una de las dos acabaría desviándose.

El **nombre es único**, sin distinguir mayúsculas, entre los jugadores de las dos
listas. El registro se niega a guardar un nombre repetido, y la comprobación de los
bots enviados carga las dos listas en modo estricto, de modo que un duplicado pone en
rojo el pull request en lugar de desaparecer con un aviso.

!!! tip "La regla general"
    Cuando una decisión de diseño no sea obvia, deja escrito el *porqué* en el
    docstring del módulo. `hanoiarena/player.py` empieza con unas treinta líneas que
    explican las decisiones de arriba. A la siguiente persona
    que lo toque —muy posiblemente tú— no le hará falta volver a deducirlas.

---

## Documentar la API automáticamente

Una referencia de API escrita a mano se queda desfasada enseguida: alguien
renombra un parámetro y la página sigue mostrando el antiguo. La solución es
generar la página **a partir de los docstrings**, para que solo haya una copia de
la verdad.

[mkdocstrings](https://mkdocstrings.github.io/) hace eso en MkDocs. Una directiva
dentro de una página:

```markdown
::: hanoiarena.game
```

renderiza la firma, las anotaciones de tipo, la tabla de argumentos y el código
fuente de cada objeto. Así se construye la
[Referencia de la API](../../game/advanced/api.md) de este proyecto.

Dos hábitos hacen que la página generada merezca leerse:

- **Escribe los docstrings con un estilo consistente.** Este proyecto usa el
  estilo Google mostrado arriba (`Args:`, `Returns:`, `Raises:`), declarado una
  sola vez en `mkdocs.yml`.
- **Documenta el *porqué*, no la firma.** La firma ya está en la página. Lo que
  quien lee no puede ver es por qué existe el parámetro.

---

**Siguiente:** [API de jugador](../../game/upload-a-bot/player-api.md) — las mismas ideas, aplicadas: el contrato público real de `hanoiarena`.

**También:** [Tests](testing.md) · [MkDocs](../documentation/mkdocs.md)
