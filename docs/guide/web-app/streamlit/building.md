# Construir la aplicación

**Streamlit** convierte un script de Python en una página web. Tú llamas a
funciones, y él dibuja widgets. No hay HTML que escribir, ni JavaScript, ni
paso de compilación, ni lenguaje de plantillas.

```console
$ pip install streamlit
$ streamlit run app.py
```

Eso abre un navegador en `localhost:8501`. Guarda el archivo y la página se
recarga sola — el ciclo de editar y ver es inmediato, y esa es la mayor parte
de por qué merece la pena usar Streamlit.

!!! note "Este repositorio no tiene una aplicación Streamlit"
    La página de Hanoi Arena es un [sitio estático](../static-web/index.md). El
    código de abajo está escrito contra la API pública de este proyecto para
    que sea concreto, pero es una ilustración de la técnica, no un archivo que
    vayas a encontrar en el repositorio.

---

## Lo único que tienes que entender: la reejecución

Streamlit no tiene árbol de componentes ni función de renderizado. En su lugar:

> **Cada vez que alguien interactúa con cualquier cosa, Streamlit ejecuta tu
> script entero otra vez, desde la primera línea hasta la última.**

```mermaid
flowchart LR
    A["alguien pulsa un botón"] --> B["el script entero se ejecuta<br/>otra vez, de arriba abajo"]
    B --> C["la página se redibuja<br/>con lo que produjo el script"]
    C --> A
```

Todo lo confuso de Streamlit es una consecuencia de esto, y todos los errores
que vas a cometer con Streamlit son una reejecución que no esperabas. Dos
corolarios inmediatos:

- **Una variable local normal no sobrevive.** Se vuelve a crear desde cero en
  cada interacción, así que un tablero guardado en una se reinicia con cada
  clic.
- **El trabajo caro se repite.** Todo lo que esté arriba del script se vuelve a
  ejecutar con cada clic, incluido cargar tu registro de jugadores.

Las soluciones a esas dos cosas son `st.session_state` y los decoradores de
caché, más abajo. Apréndetelos y Streamlit deja de sorprenderte.

---

## Widgets

La llamada a un widget hace dos cosas a la vez: dibuja el control y **devuelve
su valor actual** en esta ejecución.

```python
import streamlit as st
from hanoiarena.levels import LEVELS

niveles   = {level.name: level for level in LEVELS}
nivel     = st.selectbox("Nivel", list(niveles))           # "easy", "medium" o "hard"
semilla   = st.number_input("Semilla", min_value=0, value=0, step=1)
limite    = st.slider("Segundos por jugada", 10, 120, 60)
empezar   = st.button("Nueva partida")   # True solo en la ejecución que causó el clic
```

`st.button` es el raro: devuelve `True` en la única reejecución que provocó el
clic y `False` en todas las demás. Así que `if empezar:` no es "el botón está
pulsado", es "el botón *acaba* de pulsarse" — que es justo lo que quieres para
empezar una partida, y justo lo contrario de lo que quieres para recordar que
hay una partida en curso.

El resto del vocabulario es corto:

| Llamada | Dibuja |
| --- | --- |
| `st.write`, `st.markdown` | texto, con Markdown |
| `st.slider`, `st.number_input` | un número |
| `st.selectbox`, `st.radio` | una opción de una lista |
| `st.checkbox`, `st.toggle` | un booleano |
| `st.button` | un botón |
| `st.dataframe`, `st.table` | una tabla |
| `st.success`, `st.error`, `st.warning`, `st.info` | un mensaje de color |

---

## Maquetación

Cuatro contenedores cubren casi todo:

```python
izq, der = st.columns(2)             # uno al lado del otro
with izq:
    st.write("El tablero")
with der:
    st.write("El registro de movimientos")

with st.sidebar:                     # el panel de la izquierda
    st.selectbox("Nivel", nombres)

tab_jugar, tab_reglas = st.tabs(["Jugar", "Reglas"])
with tab_jugar:
    st.write("…")

caja = st.container()                # un hueco en el que escribir después
```

Para un tablero, `st.columns` es la respuesta honesta: una columna por poste, con sus
discos escritos encima y un botón debajo. No es bonito, pero es un tablero clicable y
funcionando en pocas líneas, y un tablero que funciona gana a un plan bonito.

```python
estado = st.session_state.state
for i, columna in enumerate(st.columns(len(estado.pegs))):
    discos = [str(disco) for disco in reversed(estado.pegs[i])]
    columna.text("\n".join(discos) or "(vacío)")
    columna.button(
        f"Poste {i + 1}", key=f"poste-{i}",
        on_click=pulsar, args=(i,), disabled=is_solved(estado),
    )
```

`on_click` recibe la función que debe ejecutarse **antes** de la reejecución que
provoca el clic. Así, cuando el script vuelve a dibujar el tablero, el movimiento ya
está hecho. Con `if columna.button(...):` el tablero de arriba ya se habría dibujado
con el estado anterior, y parecería ir un clic por detrás. `pulsar` está en el
apartado siguiente.

!!! warning "Cada widget dentro de un bucle necesita su propia `key`"
    Streamlit identifica un widget por su posición y sus argumentos. Dos
    botones creados en un bucle con la misma etiqueta chocan, y obtienes
    `DuplicateWidgetID`. Pasa una `key=` explícita construida con las variables
    del bucle, como arriba.

---

## Conservar el estado entre reejecuciones

`st.session_state` es un diccionario que sobrevive a las reejecuciones, uno por
sesión de navegador. Es donde vive la partida.

```python
import streamlit as st
from hanoiarena.game import apply_move, is_solved
from hanoiarena.levels import LEVELS, create_state

def nueva_partida(level, seed):
    st.session_state.state = create_state(level, seed)
    st.session_state.origen = None      # el poste elegido, a mitad de un movimiento
    st.session_state.aviso = ""

# Se ejecuta en cada reejecución, así que protege la inicialización.
if "state" not in st.session_state:
    nueva_partida(LEVELS[0], seed=0)

def pulsar(poste):
    """El primer clic elige de dónde sale el disco; el segundo, a dónde va."""
    origen = st.session_state.origen
    st.session_state.aviso = ""
    if origen is None:
        st.session_state.origen = poste
        return
    st.session_state.origen = None
    try:
        st.session_state.state = apply_move(st.session_state.state, (origen, poste))
    except ValueError:
        st.session_state.aviso = "Ese movimiento no es legal."

if st.session_state.aviso:
    st.error(st.session_state.aviso)
```

Un movimiento de Hanói son dos clics, y entre uno y otro hay una reejecución. Por eso
el poste de origen también tiene que estar en `st.session_state`.

El `if "state" not in st.session_state` es el idioma estándar. Sin él reinicias
el tablero en cada clic, que es el error más común que existe en Streamlit.

!!! tip "Nunca te fíes de un movimiento que te han dado"
    `apply_move` lanza una excepción con un movimiento ilegal, y en la aplicación
    web cualquiera puede intentar uno: poner un disco sobre otro menor, elegir un
    poste vacío, hacer doble clic. Envuelve la llamada y muestra un mensaje, como
    arriba, en lugar de dejar que la página muera con una traza. El motor sigue
    siendo estricto; la aplicación, educada.

!!! tip "El límite de tiempo se comprueba al pulsar"
    Entre dos clics no se ejecuta nada, así que no hay ningún reloj corriendo.
    Guarda `time.monotonic()` en `st.session_state` al empezar cada jugada, también
    la primera, y compara en `pulsar` cuánto ha pasado **antes** de aplicar el
    movimiento.

---

## No repetir el trabajo caro

Dos decoradores, y la diferencia entre ellos importa:

```python
@st.cache_data                      # para valores: resultados, dataframes, JSON
def cargar_clasificacion(path):
    return json.loads(Path(path).read_text())

@st.cache_resource                  # para objetos: conexiones, registros, modelos
def cargar_registro():
    from hanoiarena.manifest import load_players
    return load_players("players/builtin/players.yaml")
```

`cache_data` devuelve una **copia** cada vez, así que quien la llame no puede
corromper la caché. `cache_resource` devuelve **el mismo objeto**, compartido
entre sesiones — correcto para algo caro y de solo lectura, incorrecto para
cualquier cosa que guarde estado de una partida.

Si la aplicación deja ver cómo juega un bot, no uses la instancia que guarda el
registro. Un bot recuerda su plan o las posiciones por las que ha pasado, y compartirlo
entre dos visitantes hace que sus partidas interfieran. Construye uno nuevo por partida
con `type(registro.get(nombre)).create(seed)` y guárdalo en `st.session_state`.

---

## La aplicación es una cáscara

Esta es la parte que importa para el proyecto, no solo para Streamlit.

```mermaid
flowchart LR
    A["app.py<br/>widgets, maquetación, clics"] -->|llama a| B["tu paquete<br/>reglas, jugadores"]
    B -->|nuevo estado| A
```

`app.py` puede contener: llamadas a widgets, maquetación y la traducción de un
clic a un movimiento. **No** puede contener: las reglas, la fórmula de la
puntuación ni un bot. Eso vive en el paquete, que es también lo que importan los
tests, la evaluación y los bots de los demás.

La prueba es sencilla: si borrases `app.py`, ¿podrías seguir jugando una
partida completa desde un prompt de Python? Si no, la lógica se ha filtrado a
la interfaz.

---

## Estructura del proyecto

```text
tu-proyecto/
├── src/tujuego/            la librería: reglas, jugadores, API
├── app.py                  la aplicación Streamlit, en la raíz
├── requirements.txt        lo que instala el *despliegue*
├── pyproject.toml          lo que necesita la *librería*
└── tests/
```

`app.py` en la raíz es una convención, y
[Streamlit Community Cloud](cloud.md) lo buscará ahí.

`requirements.txt` no es la misma lista que las dependencias de tu
`pyproject.toml`. Es lo que el servicio instala para ejecutar la aplicación, así
que necesita Streamlit *y* tu propio paquete:

```text
streamlit>=1.36
git+https://github.com/<tu-usuario>/<tu-proyecto>@main
```

Instalar tu propio paquete desde Git —en lugar de copiar el código junto a
`app.py`— es lo que mantiene cierta la promesa de "una sola fuente de verdad"
también en el despliegue, y no solo en tu portátil. Mira
[Instalación y uso](../../python-library/installation-and-usage.md).

---

**Siguiente:** [Streamlit Community Cloud](cloud.md) — ponerla en línea.

**También:** [API](../../python-library/api.md) · [Web estática](../static-web/index.md)
