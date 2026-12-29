# Enviar un jugador nuevo

Para que tu bot aparezca en la clasificación, lo envías con un **pull request**.
Unas comprobaciones automáticas lo prueban, una persona lo revisa y, si todo está
bien, lo fusiona.

```mermaid
flowchart LR
    F["1 · Fork<br/>y rama"] --> A["2 · Tu archivo<br/>players/custom/"]
    A --> M["3 · Una entrada<br/>en players.yaml"]
    M --> V["4 · Verificar<br/>en local"]
    V --> PR["5 · Abrir<br/>el PR"]
```

---

## Antes de empezar: las normas

### El bot tiene que ser tuyo { #trabajo-propio }

- Impleméntalo **entero** tu equipo, sin reutilizar otros bots ni su código.
- Tampoco vale enviar un bot que ya existe cambiando parámetros, como el tiempo o la
  profundidad de búsqueda.
- Tienes que saber **explicar y defender** su estrategia. Si te has ayudado de una
  IA, sigue las normas de tu asignatura.

Puedes usar la biblioteca estándar de Python, `hanoiarena.game`,
`hanoiarena.levels` y `hanoiarena.player`. Un bot que importe algo de esta lista se
rechaza automáticamente:

| Prohibido importar | Por qué |
|---|---|
| `hanoiarena.solver` | ya sabe la solución exacta: el ejercicio es encontrarla tú |
| `hanoiarena.evaluation` | es la maquinaria que juzga a los bots |
| `players` | son los bots de otras personas |

### El nombre tiene que ser único

El nombre es lo que devuelve `get_name()`. No puede coincidir con el de **ningún**
otro bot, ni enviado ni de referencia (`random`, `greedy`, `recursive`). No se
distinguen mayúsculas: `Greedy` también está cogido.

Si el nombre está repetido, la comprobación **Custom players** falla y el pull
request no se puede fusionar.

---

## Paso 1 — Fork y rama

Haz un fork de [`jparisu/hanoi-arena`](https://github.com/jparisu/hanoi-arena), clona
tu fork y crea una rama:

```bash
git clone https://github.com/<tu-usuario>/hanoi-arena
cd hanoi-arena
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
git checkout -b add-my-bot
```

---

## Paso 2 — Añade el archivo de tu bot

Crea `players/custom/<tu_bot>.py` con tu clase. La estructura está en el
[ejemplo de la API de jugador](player-api.md#empieza-copiando-esto).

---

## Paso 3 — Regístralo en el manifiesto

Añade **exactamente una entrada** al final de
[`players/custom/players.yaml`](https://github.com/jparisu/hanoi-arena/blob/main/players/custom/players.yaml),
debajo de `players:`:

```yaml
players:
  - file: my_bot.py
    class: MyBot
```

| Campo | Significado |
|-------|-------------|
| `file` | el archivo `.py`, que se busca en `players/custom/` |
| `class` | el nombre de tu clase |

El nombre, los autores, la descripción y el icono salen de la clase, así que aquí no
se repiten.

---

## Paso 4 — Verifica en local

Son las mismas comprobaciones que hará el pull request:

```bash
ruff check players/custom              # estilo y errores evidentes
mypy players/custom/my_bot.py          # tipos
pytest tests/test_custom_players.py    # nombre, importaciones y partidas sin fallos
```

Y ahora mira su puntuación, comparada con la de `recursive`:

```bash
hanoi-evaluate --player my-bot --player recursive
```

`my-bot` es el nombre que devuelve `get_name()`, no el del archivo. Las pruebas dicen
si tu bot **funciona**; la evaluación dice si es **bueno**, y además es más estricta
con el tiempo.

---

## Paso 5 — Abre el pull request

Sube tu rama y abre un PR desde tu fork. La descripción ya trae la lista de
comprobación del envío: complétala.

En cada push al PR se ejecutan tres comprobaciones:

| Comprobación | Qué mira |
|---|---|
| **Custom players** | tu bot: estilo, tipos, nombre único, importaciones permitidas y partidas de los tres niveles sin ningún fallo |
| **Tests** | que el resto del proyecto sigue funcionando, en tres versiones de Python |
| **Docs** | que la documentación se construye sin avisos |

Las tres son obligatorias: **con una en rojo no se puede fusionar**.

Si todo esto te resulta nuevo, la [Guía](../../guide/index.md) cubre
[forks y ramas](../../guide/github/workflow.md),
[pull requests](../../guide/github/pull-requests.md) y
[qué hacen las comprobaciones de CI](../../guide/github/actions.md).

---

## Criterios de aceptación { #criterios-de-aceptacion }

Tu PR se fusiona solo si cumple **los tres**:

| | Criterio | Qué se mira |
|---|---|---|
| 1 | **Diseño** | un archivo en `players/custom/` y una entrada en el manifiesto; código mínimo y legible |
| 2 | **Corrección** | las comprobaciones en verde: movimientos legales, sin excepciones y con cada movimiento a tiempo |
| 3 | **Sin código malicioso** | quien revisa lee el código: nada de red, archivos, subprocesos, `eval`/`exec` ni código ofuscado. Tampoco dependencias externas |

No hace falta resolver todas las partidas: una sin resolver puntúa 0, pero no impide
fusionar el bot. **Fallar** sí lo impide.

---

## Después de fusionarlo

No tienes que hacer nada más. Al fusionar el PR, la evaluación se ejecuta sola, con
todos los bots, y al terminar se actualiza el
[marcador](https://jparisu.github.io/hanoi-arena).

---

**Siguiente:** [La evaluación](../advanced/evaluation.md) — qué partidas juega tu bot
y cómo se puntúan.
