# La página web

La [página en vivo](https://jparisu.github.io/hanoi-arena) es un **sitio estático**
servido por GitHub Pages. Carga [Pyodide](https://pyodide.org) (Python compilado para
el navegador) y ejecuta **el mismo** código de Python que la evaluación: las reglas, la
puntuación y los bots.

!!! quote "Una única fuente de verdad"
    Las reglas **nunca** se reescriben en JavaScript. JavaScript solo dibuja los
    postes, recoge los clics y lleva el reloj.

La página está en inglés. Tiene un menú y tres pantallas: **Play** para jugar,
**Scoreboard** para la clasificación y **About** con un resumen de las reglas.

---

## Jugar

1. Elige un nivel (**easy**, **medium**, **hard**) o **custom** para decidir tú los
   postes, los discos y la salida: la torre, una aleatoria o la posición que quieras.
   Si la salida es aleatoria, la **semilla** decide cuál es.
2. Elige quién juega: tú o cualquier bot.
3. Pulsa **Start**. Hasta entonces los discos están ocultos, porque el reloj también
   cuenta en el primer movimiento.
4. Pulsa el poste de origen y después el de destino. También funcionan las teclas `1`
   a `4`, y `Esc` para cancelar.

| | Qué ofrece | Detalle |
|---|---|---|
| ↩ | **Undo** | deshace el último movimiento y la partida queda marcada como hecha con ayuda |
| 💡 | **Hint** | enseña un movimiento óptimo y también la marca |
| 🤖 | **Ver a un bot** | con pausa, paso a paso y la velocidad que elijas |
| ⏪ | **Línea temporal** | vuelve a ver cualquier momento de la partida |
| 🔗 | **Compartir** | un enlace a la misma partida para que otra persona la intente, o a la repetición de tus movimientos |

Al terminar ves la puntuación, tu coste, el coste óptimo y el tiempo por movimiento.
El coste óptimo no aparece antes, porque sería una pista.

En **custom** se puede elegir hasta 10 discos con 3 postes y hasta 8 con 4. Con más
discos y 4 postes no se podría calcular el coste óptimo en un tiempo razonable.

!!! note "Los postes se cuentan distinto"
    En la página van del **1** al 4, porque es lo natural para una persona. En Python
    van del **0** al 3. El movimiento `(0, 2)` es «peg 1 → 3» en la página.

---

## El tiempo { #el-tiempo }

| Quién juega | Límites |
|---|---|
| **Una persona** | 60 segundos por movimiento, incluido el primero. Puedes cambiarlos o quitar el límite |
| **Un bot** | los mismos que en la [evaluación](evaluation.md#los-limites): 1 s por movimiento, 1 s para construirse, 30 s en total |

Si se te acaba el tiempo, la partida termina sin resolver. Deshacer un movimiento no
reinicia el reloj.

!!! warning "En el navegador, el límite de un bot se comprueba después"
    El navegador no puede interrumpir a un bot mientras piensa. Mira el reloj **cuando
    responde**: si ha tardado demasiado, la partida termina. Pero si un bot no responde
    nunca, la página se queda bloqueada y hay que cerrarla.

    Además, Python es más lento en el navegador: un bot que va justo puede agotar el
    tiempo aquí y no en la evaluación. La que cuenta es la evaluación, que sí puede
    detener a un bot.

---

## Cómo carga

```mermaid
flowchart LR
    Z["🔨 build_web.py<br/>→ py.zip"] --> P["🐍 Pyodide<br/>arranca"]
    P --> U["📦 descomprime<br/>e importa"]
    U --> G["🔌 webglue.init()<br/>carga los bots"]
    G --> J["🖱️ window.HANOI<br/>lo llama el JavaScript"]
```

1. `scripts/build_web.py` empaqueta la librería, la carpeta `players/` y el puente
   `webglue.py` en `web/py.zip`.
2. En el navegador, `pyodide-bootstrap.js` arranca Pyodide, descarga `py.zip`, lo
   descomprime e importa `webglue`.
3. `webglue.init()` lee los manifiestos y carga los bots.
4. La página llama a `window.HANOI` para cada movimiento, pista y puntuación.

Entre Python y JavaScript solo viajan **textos JSON**. Un estado es el resultado de
[`State.to_dict()`][hanoiarena.game.State.to_dict] y un movimiento es una lista
`[origen, destino]`.

Los enlaces compartidos solo llevan la receta de la partida y los movimientos. Python
los comprueba y los vuelve a jugar uno a uno: nadie puede inventarse una puntuación
cambiando el enlace.

---

## El marcador

La pantalla **Scoreboard** descarga [`leaderboard.json`](scoreboard.md) y lo muestra.
No juega ninguna partida: los resultados vienen de la evaluación que se ejecuta en
GitHub. Las partidas de las personas no se guardan en ningún sitio.

---

**Siguiente:** [Referencia de la API](api.md) — todos los nombres públicos, generados
desde el código.
