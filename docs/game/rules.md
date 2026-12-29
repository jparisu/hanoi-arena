# Reglas del juego

Las Torres de Hanói son un juego de **un solo jugador**. Hay varios **postes** y
una torre de **discos** de distinto tamaño. El objetivo es llevar la torre
completa al **último poste**, pagando lo menos posible.

```text
      poste 0        poste 1        poste 2 (objetivo)

         1              ·              ·
        222             ·              ·
       33333            ·              ·
      4444444           ·              ·
```

---

## Cómo se juega

En cada turno mueves **un disco** de un poste a otro, y pagas su **tamaño**: mover el
disco 3 cuesta 3. Solo hay dos reglas:

- solo se puede mover el disco **de arriba** de un poste;
- un disco **nunca** puede quedar encima de otro más pequeño.

La partida está resuelta cuando **todos** los discos están en el último poste.

!!! example "Un movimiento"
    Desde la posición de arriba, mover el disco 1 al poste 2:

    ```text
      poste 0        poste 1        poste 2 (objetivo)

         ·              ·              ·
        222             ·              ·
       33333            ·              ·
      4444444           ·              1
    ```

    El movimiento se escribe `(0, 2)`: del poste 0 al poste 2. No hace falta decir
    qué disco es, porque siempre es el de arriba.

    Ahora el disco 2 puede ir al poste 1, pero no al poste 2, porque quedaría
    encima del disco 1, que es más pequeño.

---

## Los conceptos

| Concepto | Cómo se representa | Ejemplo |
|---|---|---|
| **Disco** | un número, que es su tamaño: el `1` es el más pequeño | `4` |
| **Poste** | un número, contando desde `0` | `2` |
| **Posición** | los discos de cada poste, de abajo arriba | `((4, 3, 2), (), (1,))` |
| **Movimiento** | `(poste de origen, poste de destino)` | `(0, 2)` |
| **Coste** | la suma de los tamaños de los discos que has movido | `26` |

---

## Los niveles

| Nivel | Postes | Discos | Salida |
|---|---|---|---|
| **easy** | 3 | 4 | la torre completa en el primer poste |
| **medium** | 4 | 6 | la torre completa en el primer poste |
| **hard** | 4 | 7 | cada disco en un poste al azar |

En **hard**, una **semilla** (un número) decide la salida: la misma semilla da siempre
la misma partida. En la [página web](advanced/web.md) también puedes crear partidas a
tu medida.

---

## Cuándo termina

- **Resuelta**: la torre completa está en el último poste.
- **Sin resolver**: se ha acabado el tiempo. La partida de un bot también termina así
  si hace un movimiento ilegal o si falla.

---

## La puntuación

Una partida se mide con **dos criterios separados**: puntuación y tiempo.

La puntuación va de 0 a 100 y compara lo que has pagado con el mínimo posible:

```text
puntuación = 100 × coste óptimo / coste pagado       (0 si no la resuelves)
```

!!! example "Un caso real"
    El nivel **medium** se puede resolver pagando 50. El bot `recursive` lo
    resuelve pagando 120, así que su puntuación es `100 × 50 / 120 = 41,7`.

Un 100 significa que no se puede hacer mejor, y un 50 que has pagado el doble de lo
necesario. El tiempo por movimiento se muestra aparte y **nunca** cambia la
puntuación ni el puesto en la clasificación.

---

## ¿Cómo de grande es el juego?

Cada disco puede estar en cualquier poste, y dentro de un poste solo hay un orden
posible. Por eso hay exactamente `postes ^ discos` posiciones:

| Postes | Discos | Posiciones |
|---|---|---|
| 3 | 4 | 81 |
| 3 | 7 | 2.187 |
| 4 | 6 | 4.096 |
| 4 | 7 | 16.384 |
| 4 | 12 | 16.777.216 |

Con 4 postes, cada disco más multiplica el tamaño por cuatro.

!!! info "Con sinceridad: qué parte es difícil"
    - **Con 3 postes el juego está resuelto.** La recursión de los libros da la
      solución de menor coste desde cualquier salida. El bot
      `recursive` ya la aplica y saca un 100. Ahí solo puedes empatar.
    - **Con 4 postes y salida aleatoria está el reto.** Ningún bot de referencia
      juega bien ahí: `recursive` se queda en unos 28 puntos de 100.
    - Un ordenador puede recorrer 16.384 posiciones, pero un bot tiene **1 segundo
      por movimiento**. La dificultad es buscar **bien**, no solo buscar.

    Por eso Hanói es el proyecto de ejemplo y aparece tachado en la lista de
    juegos de la práctica: tu juego debe ser más difícil de resolver por búsqueda
    exhaustiva.

---

## Qué ideas de búsqueda se pueden aplicar

El juego es un **problema de búsqueda**: cada posición es un nodo, cada movimiento
legal es una arista con un coste, y buscas el camino más barato hasta el
objetivo. Estas son las ideas de la asignatura que encajan, y la pregunta que
debes hacerte con cada una:

| Idea | Qué garantiza | Pregúntate |
|---|---|---|
| **Anchura (BFS)** | la solución con **menos movimientos** | ¿es también la más barata? |
| **Coste uniforme** | la solución **más barata** | ¿cuántas posiciones visita antes de llegar? ¿Cabe en 1 segundo? |
| **A\*** | la más barata, si la heurística nunca se pasa (es *admisible*) | ¿cuánto se ahorra respecto al coste uniforme? |
| **Voraz o con profundidad limitada** | nada, pero es rápida | ¿cómo evita dar vueltas? |

!!! warning "Menos movimientos no siempre es más barato"
    Con 4 postes y 7 discos, en 1 de cada 5 posiciones **ninguna** de las
    soluciones con menos movimientos es la más barata. (Lo hemos calculado con el
    solucionador del proyecto, sobre las 16.384 posiciones.)

!!! tip "Cómo empezar a pensar una heurística"
    Una heurística estima cuánto queda. Para que A\* siga dando la solución más
    barata, nunca puede estimar de más. Empieza con una pregunta sencilla: si un
    disco no está en el poste objetivo, ¿cuántas veces tendrá que moverse, **como
    mínimo**? ¿Y cuánto cuesta eso? Después intenta
    afinarla: cuanto más se acerque a la realidad sin pasarse, menos posiciones
    visitarás.

### Recuerda posiciones, no estados { #recuerda-posiciones }

El estado que recibe un bot incluye también el coste pagado y los movimientos
hechos. Si vuelves a la misma posición por otro camino, el **estado es distinto**
aunque los discos estén igual:

```python
from hanoiarena.game import apply_move, new_state

start = new_state([[2, 1], [], []])
back = apply_move(apply_move(start, (0, 1)), (1, 0))   # ida y vuelta

print(back == start)            # False: ha pagado 2 y ha hecho 2 movimientos
print(back.pegs == start.pegs)  # True: es la misma posición
```

Una búsqueda que guarda estados visitados nunca reconoce una posición repetida, y
no termina. Guarda `state.pegs`.

---

**Siguiente:** [Primeros pasos](advanced/getting-started.md) — instala el paquete y
juega una partida. O ve directo a la [API de jugador](upload-a-bot/player-api.md)
para escribir tu bot.
