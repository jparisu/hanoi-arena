# Pruebas

Las pruebas son código que comprueba tu código. Son lo que te permite cambiar una
librería con confianza: si un cambio rompe algo, una prueba lo detecta al
instante en lugar de que un usuario se entere más tarde. Esta página explica por
qué importan, cómo se organiza la carpeta `tests/`, cómo escribirlas y ejecutarlas
con **pytest**, y cómo se convierten en una puerta automática en cada pull request.

---

## Por qué pruebas unitarias

Una **prueba unitaria** ejercita una pieza pequeña de la librería de forma
aislada y afirma que se comporta como se espera. Su verdadero valor aflora con el
tiempo:

| Te da | Lo que eso significa un martes cualquiera |
|---|---|
| 🛡️ **Detectan regresiones** | cambias cómo calcula `solver.py` el coste óptimo y sabes al instante si has roto las puntuaciones que dependen de él |
| 🔧 **Refactorizar sin miedo** | puedes reescribir las entrañas de la [API](api.md) con libertad: una suite en verde demuestra que el comportamiento público no ha cambiado |
| 📖 **Documentan** | una prueba es un ejemplo ejecutable de cómo se llama a una función y qué debería devolver |
| 🤝 **Habilitan el trabajo en equipo** | confías en el pull request de otra persona sin releerlo entero, porque las comprobaciones están en verde |

El coste es pequeño y se paga una vez; el beneficio se acumula cada vez que el
código cambia.

---

## La estructura `tests/`

Las pruebas viven en una carpeta `tests/` de nivel superior, mantenida fuera del
paquete que se distribuye (véase [Organización](organization.md)). La suite
**refleja el código fuente**: cada parte de la librería tiene su archivo
`test_*.py` correspondiente, de modo que es obvio dónde vive una prueba y dónde
falta.

```text
tests/
├── test_game.py            # las reglas: movimientos legales, aplicar, final
├── test_levels.py          # los niveles y las posiciones iniciales
├── test_solver.py          # el coste óptimo
├── test_players.py         # los jugadores de referencia
├── test_custom_players.py  # todo bot enviado respeta el contrato
├── test_manifest.py        # players.yaml se carga y se valida correctamente
├── test_evaluation.py      # sobrevive a bots colgados, rotos y tramposos
└── test_web*.py            # el puente del navegador y los archivos de la página
```

`test_game.py` acompaña a `src/hanoiarena/game.py`, y `test_evaluation.py` a
`src/hanoiarena/evaluation.py`. Un módulo de código, un módulo de pruebas: ese
emparejamiento es toda la convención.

Dos convenciones de nombres permiten a pytest **descubrir** las pruebas
automáticamente, sin registro:

- los *archivos* de prueba se llaman `test_*.py`,
- las *funciones* de prueba se llaman `test_*`.

La forma más simple — llama a la cosa y afirma algo sobre ella:

```python
# tests/test_game.py
from hanoiarena import game
from hanoiarena.game import is_legal, new_state

def test_a_disc_cannot_rest_on_a_smaller_one():
    state = new_state([[2], [1], []])
    assert not is_legal(state, (0, 1))
    assert is_legal(state, (1, 0))


def test_solved_only_on_the_target_peg():
    assert game.is_solved(new_state([[], [], [2, 1]]))
    assert not game.is_solved(new_state([[], [2, 1], []]))
    assert game.is_solved(new_state([[], [2, 1], []], target=1))
```

Cada función prueba un hecho, y su nombre dice cuál es — de modo que un informe
de fallo se lee como una frase:
`test_a_disc_cannot_rest_on_a_smaller_one failed`.

---

## Escribir y ejecutar pruebas con `pytest`

[pytest](https://docs.pytest.org/) es el ejecutor de pruebas estándar de facto de
Python. Instálalo mediante el extra `dev` y ejecuta toda la suite con una
palabra:

```bash
pip install -e ".[dev]"
pytest
```

!!! tip "Instala el paquete antes de probarlo"
    El paquete vive bajo `src/`, que Python no busca por defecto, así que un
    `pytest` a secas en un clon recién hecho falla con
    `No module named 'hanoiarena'`. La instalación editable (`pip install -e .`) es
    lo que lo pone en la ruta — y hace que las pruebas se ejecuten contra la
    librería exactamente como la recibe un usuario. Las partes del proyecto que
    *no* son paquetes instalados, como `players/` y `web/`, las pone en la ruta
    `conftest.py`.

```console
$ pytest -q tests/test_game.py
.........................................                                [100%]
41 passed in 0.04s
```

Las funciones del día a día que usarás:

- **Aserciones.** Simples sentencias `assert` — pytest las reescribe para mostrar
  los valores reales en caso de fallo, así que rara vez necesitas nada más.
- **Parametrización.** Ejecuta la misma prueba sobre muchas entradas con
  `@pytest.mark.parametrize`, en lugar de copiar y pegar. Este proyecto la usa
  para que cada jugador de referencia juegue en *cada* nivel:

    ```python
    @pytest.mark.parametrize("cls", [Random, Greedy, Recursive])
    @pytest.mark.parametrize("level", LEVELS, ids=lambda lv: lv.name)
    def test_reference_players_solve_every_level(cls, level):
        result = play_game(cls, create_state(level, 1), seed=1, use_subprocess=False)
        assert result.result == SOLVED, result.detail
    ```

    Tres jugadores por tres niveles son 9 pruebas escritas una sola vez. Si una
    falla, su nombre dice qué jugador y qué nivel.

- **Fixtures.** Preparación reutilizable compartida entre pruebas (un documento de
  ejemplo, un archivo temporal), declarada una vez y solicitada por su nombre.
- **Ejecutar un subconjunto** mientras te centras en un área:

    ```bash
    pytest tests/test_game.py              # un archivo
    pytest -k hung                         # pruebas cuyo nombre contiene "hung"
    pytest -x                              # para en el primer fallo
    ```

!!! tip "Prueba el comportamiento, no la implementación"
    Afirma sobre lo que una función *devuelve o hace*, no sobre cómo lo hace. Así
    tus pruebas siguen pasando a través de refactorizaciones internas y solo fallan
    cuando el comportamiento realmente cambia — que es de lo que se trata.

---

## Probar un contrato que implementan otros

Cuando tu librería define una interfaz que rellenan personas de fuera (véase
[API § Diseñar una API que otros implementan](api.md#disenar-una-api-que-otros-implementan)),
las pruebas más valiosas son las que comprueban **todas** las implementaciones
contra las mismas reglas. En este proyecto, cada bot enviado juega en todos los
niveles:

```python
# tests/test_custom_players.py
@pytest.mark.parametrize("level", LEVELS, ids=lambda level: level.name)
@pytest.mark.parametrize("name", CUSTOM_NAMES)
def test_plays_every_level_without_failing(name, level):
    """Not solving a game is allowed; crashing, hanging or cheating is not."""
    for seed in SEEDS:
        result = play_game(_kind(name), create_state(level, seed), seed=seed, limits=LIMITS)
        assert result.result not in FAILURES, f"seed {seed}: {result.result}: {result.detail}"
```

`CUSTOM_NAMES` sale de `players/custom/players.yaml`, así que un bot nuevo queda
cubierto en cuanto se añade su línea. El mismo archivo comprueba que ningún nombre se
repite y que el bot no importa la solución ni a otro jugador. Se ejecuta en su propio
workflow, para que un bot roto no ponga en rojo los pull requests de los demás.

Igual de valiosas: las pruebas que afirman que tu librería sobrevive a una
implementación que se porta mal. `tests/test_evaluation.py` define bots rotos a
propósito: `Crashes` lanza una excepción, `Illegal` hace trampas, `Hangs` no responde
nunca, `Circles` mueve siempre el mismo disco de un lado a otro, `HangsAtBirth` se
cuelga al construirse. Las pruebas afirman que cada uno pierde su propia partida, con
el motivo anotado, y que la ejecución continúa. Esa es la diferencia entre un ejecutor que funciona y un
ejecutor que puedes dejar desatendido con el código de un desconocido dentro.

---

## Pruebas en integración continua

Ejecutar las pruebas en local está bien; ejecutarlas **automáticamente en cada
cambio** es lo que las convierte en una verdadera red de seguridad. El
[workflow `tests.yml`](../github/actions.md#ejecutar-las-pruebas) ejecuta `ruff`,
`mypy` y `pytest` en tres versiones de Python para cada push y pull request, de
modo que un cambio roto se señala en GitHub antes de que nadie lo fusione.

El paso final es hacer que esa comprobación sea **obligatoria**: con la
[protección de ramas](../github/repository-configuration.md#comprobaciones-de-estado-obligatorias),
un pull request no puede fusionarse mientras sus pruebas estén en rojo. El `pytest`
local, la CI y la protección de ramas forman entonces una cadena — detectas
problemas pronto, la CI detecta lo que se te escapó, y las reglas se aseguran de que
nada roto llegue a `main`.

---

**Siguiente:** [GitHub Actions](../github/actions.md) — el workflow que ejecuta estas pruebas.

**También:** [Configuración del repositorio](../github/repository-configuration.md) · [`tests/test_players.py`](https://github.com/jparisu/hanoi-arena/blob/main/tests/test_players.py)
