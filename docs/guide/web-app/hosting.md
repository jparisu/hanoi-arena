# Alojamiento

Una **aplicación web** son tres cosas: un navegador, una URL y algo al otro
lado de esa URL. Esta página trata de ese "algo al otro lado" — qué puede ser,
qué cuesta y cuál es la distinción que decide todo lo demás.

Acierta con esta elección primero. Determina cuál de las dos rutas de esta
sección tomas, cómo despliegas y qué le está permitido hacer a tu aplicación.

---

## Estático o dinámico

Un servicio es **estático** si solo entrega archivos que ya tiene, sin
modificarlos. Es **dinámico** si ejecuta tu código en cada petición.

```mermaid
flowchart LR
    subgraph Dinamico["Dinámico"]
        direction LR
        B2["navegador"] -->|petición| S["un proceso,<br/>ejecutando tu código"]
        S -->|respuesta generada| B2
    end
    subgraph Estatico["Estático"]
        direction LR
        B1["navegador"] -->|petición| F["una carpeta de archivos"]
        F -->|el archivo, tal cual| B1
    end
```

Todo se deduce de esa línea:

| | Estático | Dinámico |
| --- | --- | --- |
| El servicio | sirve archivos | ejecuta un proceso |
| Tu código se ejecuta | en el navegador de quien visita | en el servidor |
| Cuesta | prácticamente nada | una máquina, siempre encendida |
| Se duerme | nunca | en un plan gratuito, sí |
| Puede guardar un secreto | **no** | sí |
| Puede escribir en una base de datos | no | sí |
| Falla cuando | casi nunca | el proceso se muere |

!!! warning "Todo lo que envías a un sitio estático es público"
    No "difícil de encontrar" — público. Cualquiera que abra las herramientas
    de desarrollo puede leer todos los archivos que carga el navegador:
    tu JavaScript, tu JSON y cualquier cosa que hayas incrustado en ellos. No
    existe tal cosa como una clave de API escondida en una página estática. Si
    tu diseño necesita un secreto, necesitas un servicio dinámico — y entonces
    también necesitas mantener ese secreto fuera del repositorio.

---

## Interactivo no significa dinámico

El error habitual es suponer que una página que *hace cosas* necesita un
servidor. No lo necesita. El navegador es un ordenador capaz, y a un servicio
estático le parece perfectamente bien entregarle un programa para que lo
ejecute.

La página de este repositorio es estática. Deja jugar una partida completa de las
Torres de Hanói, comprueba los movimientos, mide el tiempo, calcula la puntuación,
enseña cómo juega un bot y dibuja un marcador — sin servidor por ningún lado. Lo
consigue enviando el **motor Python real** al navegador mediante
[Pyodide](static-web/pyodide.md), y el marcador con un `fetch()` de un archivo
JSON que un [workflow automático](../github/actions.md) ha generado.

La regla práctica:

> Si todo lo que hace tu aplicación puede ocurrir en la máquina de quien la
> visita, y todo lo que necesita leer puede ser un archivo, puede ser estática.

Un juego por turnos de un jugador cabe en esa frase con espacio de sobra. Las reglas
son funciones puras, el bot es un objeto que devuelve un movimiento y el tablero son
unos cuantos números.

---

## Dónde viven los datos cuando no hay base de datos

Vas a querer guardar *algo* — un marcador, unos resultados, una partida. Sin
base de datos, las opciones, de menos a más esfuerzo:

| Dónde | Sobrevive | Úsalo para |
| --- | --- | --- |
| **Un archivo JSON en el repositorio** | para siempre, y con historial | resultados, clasificaciones, lo que produzca un job |
| **La URL** | mientras el enlace exista | una partida que se pueda compartir |
| **`localStorage`** | en ese navegador, hasta que se borre | un tema, una preferencia, un borrador |
| **En memoria** | hasta recargar | la partida en curso |

La primera fila es la que menos se usa y más rinde. Un archivo del que hace
commit un [workflow](../github/actions.md) es una base de datos de solo lectura
perfectamente válida: tiene historial, es gratis, y leerlo desde una página estática
es un `fetch()`. La clasificación de este repositorio es exactamente eso. Vive en una
rama aparte, `scores`, para no mezclar resultados con código ni saltarse la
protección de `main`, y el despliegue la copia junto a la página — mira
[El marcador](../../game/advanced/scoreboard.md).

Ninguna de estas opciones comparte datos *entre visitantes distintos*: para eso hace
falta un servidor.

---

!!! note "Elijas lo que elijas, la lógica se queda en la librería"
    La aplicación es una **cáscara**. Dibuja el tablero, lee los clics y llama
    a tu paquete; nunca contiene una copia de las reglas. Si la aplicación web
    sabe por su cuenta cuándo está resuelta la partida, tienes dos implementaciones que mantener
    sincronizadas, y una de las dos va a estar mal. Mira
    [API](../python-library/api.md).

---

**Siguiente:** [Streamlit](streamlit/index.md) — la ruta de solo Python.

**También:** [Web estática](static-web/index.md) · [GitHub Pages](../github/pages.md)
