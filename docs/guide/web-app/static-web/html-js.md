# HTML, CSS y JavaScript

Una página web son tres lenguajes con tres funciones, y mantenerlos separados
es la mayor parte de lo que significa "bien construida":

| | Es | Vive en |
| --- | --- | --- |
| **HTML** | el contenido y su estructura | `index.html` |
| **CSS** | la apariencia | `style.css` |
| **JavaScript** | el comportamiento | `app.js` |

Tres archivos, tres asuntos. Los atributos `style="…"` en línea y los
manejadores `onclick="…"` funcionan, y son la forma en que una página se vuelve
imposible de mantener para la tercera semana.

---

## La página más pequeña que funciona

```html
<!DOCTYPE html>
<html lang="es">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Mi juego</title>
    <link rel="stylesheet" href="style.css" />
  </head>
  <body>
    <h1>Mi juego</h1>
    <div id="board"></div>
    <button id="new-game">Nueva partida</button>

    <script src="app.js"></script>
  </body>
</html>
```

Tres detalles de ahí no son decoración:

- **`<meta name="viewport">`** es lo que hace que la página se pueda usar en un
  móvil. Sin él, un navegador móvil renderiza a anchura de escritorio y lo
  reduce.
- **Los atributos `id`** son los asideros que usa JavaScript. Dale uno a todo
  lo que el script necesite encontrar.
- **`<script>` al final de `<body>`** se ejecuta después de que existan los
  elementos de arriba. Un script en `<head>` se ejecuta primero y no encuentra
  nada.

---

## El DOM, en cuatro llamadas

El navegador convierte tu HTML en un árbol de objetos —el **DOM**— que JavaScript
puede leer y modificar. Ese es todo el ciclo de una página estática:

```mermaid
flowchart LR
    H["📄 HTML<br/>la estructura"] --> D["🌳 DOM<br/>el árbol en memoria"]
    D --> J["⚡ JavaScript<br/>lo lee y lo cambia"]
    J --> D
    C["🎨 CSS"] --> D
```

El **DOM** es el modelo de objetos vivo que el navegador tiene de la página.
Cambiarlo cambia lo que hay en pantalla, de inmediato. No necesitas casi nada
de su superficie:

```js
const status = document.getElementById("status");      // encuentra un elemento
const pegs = document.querySelectorAll(".peg");        // varios, por selector CSS

status.textContent = "Te quedan 12 s";                 // escribe texto, con seguridad
status.classList.toggle("urgent", secondsLeft <= 10);  // añade/quita una clase

document.getElementById("new-game")
        .addEventListener("click", () => newGame());   // reacciona a algo
```

`textContent` en vez de `innerHTML` es una costumbre que conviene coger:
`textContent` escribe texto, `innerHTML` interpreta marcado, y lo segundo
convierte cualquier cadena que no hayas escrito tú en una forma de inyectar
HTML en tu página. No es un peligro teórico: el nombre y la descripción de un bot los
escribe quien lo envía, y un enlace compartido lo puede escribir cualquiera. Este
repositorio no mete nunca datos en `innerHTML`; todo el texto que viene de fuera pasa
por `textContent`, a través del ayudante de abajo.

**Construye elementos, no concatenes cadenas.** Un ayudante pequeño se amortiza
en una hora. Este es el de
[`web/js/core.js`](https://github.com/jparisu/hanoi-arena/blob/main/web/js/core.js):

```js
const el = (tag, cls, txt) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (txt != null) e.textContent = txt;
  return e;
};
```

---

## Cargar datos sin backend

Una página estática no puede consultar una base de datos, pero sí puede leer un
archivo que esté a su lado:

```js
async function loadScoreboard() {
  const resp = await fetch("leaderboard.json", { cache: "no-store" });
  if (resp.status === 404) {
    showMessage("No leaderboard yet. It appears after the first run of the Evaluation workflow.");
    return;
  }
  if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
  renderScoreboard(await resp.json());
}
```

Ese es todo el mecanismo detrás del marcador de este proyecto: un
[workflow](../../github/actions.md) evalúa a los bots y guarda `leaderboard.json` en
la rama `scores`, el despliegue lo copia junto a la página, y la página lo descarga.
Solo lectura, versionado, gratis y sin servidor de por medio.

El caso **404** va aparte porque no es un error: en un proyecto recién publicado
todavía no se ha evaluado nada. Cualquier otro fallo sí lo es, y se enseña con su
mensaje. Si los dos dicen «aún no hay datos», un archivo roto pasa desapercibido
durante semanas.

`{ cache: "no-store" }` importa más de lo que parece. Sin eso, un navegador te
servirá tan tranquilo la copia de ayer de un archivo que un workflow actualizó
hace una hora, y te vas a pasar una tarde depurando una evaluación que se ejecutó
perfectamente.

!!! warning "Todo lo que envías es público"
    No hay una mitad privada en un sitio estático. Tu JavaScript, tu JSON y
    cualquier cosa incrustada en ellos los puede leer cualquier visitante con
    las herramientas de desarrollo abiertas. Nunca pongas un token, una
    contraseña o una solución en un archivo que el navegador descarga. Si
    necesitas un secreto, necesitas un servidor — mira
    [Alojamiento](../hosting.md).

---

## Un límite de tiempo por jugada

El reloj de una persona vive en la página. Así es el de este repositorio, en
[`web/js/play.js`](https://github.com/jparisu/hanoi-arena/blob/main/web/js/play.js):

```js
function tick() {
  const spent = now() - G.since;
  if (G.limitMs !== null && spent > G.limitMs) return timeOut();
  renderClock();
  G.timer = setTimeout(guard("Clock", tick), CLOCK_TICK_MS);
}
```

`now()` es `performance.now()`, y `G.since` el instante en que empezó la jugada. Cuatro
detalles hacen que funcione:

- **Resta instantes, no cuentes tics.** Un navegador retrasa los temporizadores de una
  pestaña en segundo plano; un contador que suma uno por tic se queda atrás.
- **Compruébalo también al recibir el movimiento.** Entre dos tics puede llegar una
  jugada fuera de tiempo.
- **La primera jugada también cuenta.** Hasta que se pulsa **Start**, el tablero está
  tapado. Si no, cualquiera puede pensar la partida entera antes de que empiece el
  reloj.
- **El límite es un dato.** Aquí son 60 segundos que se pueden cambiar, y `null`
  significa sin límite.

---

## Que siga siendo legible según crece

Sin framework. React, Vue y Svelte son buenas herramientas que quieren todas un
paso de compilación, un `node_modules` y una segunda cadena de herramientas en
un proyecto cuyo lenguaje real es Python. Para la interfaz de un juego, los
archivos planos bastan, y siguen bastando con mil líneas si los repartes.

La página de este repositorio tiene unas 2.000 líneas y ningún paso de
compilación para el JavaScript. Lo que la mantiene legible:

**Un archivo por pantalla.**
[`web/js/`](https://github.com/jparisu/hanoi-arena/tree/main/web/js) contiene
`core.js` (los ayudantes que usa todo), luego `play.js` y `scoreboard.js` —una
pantalla cada uno— y `main.js`, que arranca y conecta. Las otras dos pantallas, el
menú y *About*, solo son HTML.

**Fragmentos de HTML.** El marcado de cada pantalla es su propio archivo bajo
`web/screens/`, descargado e insertado al arrancar:

```js
const parts = await Promise.all(
  SCREENS.map(async (name) => {
    const resp = await fetch(`screens/${name}.html`, { cache: "no-store" });
    if (!resp.ok) throw new Error(`screens/${name}.html → HTTP ${resp.status}`);
    return resp.text();
  }),
);
host.innerHTML = parts.join("\n");
```

Cuatro pantallas en un `index.html` es un archivo incómodo de editar. Cuatro archivos,
insertados en una página, siguen siendo una sola página, así que el motor de Python
arranca una vez en lugar de una por pantalla. Aquí `innerHTML` es correcto: son
archivos del propio repositorio, no datos.

**Un único renderizador.** El tablero lo dibuja una sola función de `core.js`,
`paintBoard(container, state, { discs, onPick, marks })`, siempre a partir del estado.
La misma sirve para la partida de una persona, la de un bot y una repetición: sin
`onPick`, el tablero es de solo lectura. Dos copias de un renderizador divergen; una
copia no puede.

---

## Fallar en voz alta

Una página estática no tiene log de servidor. Cuando algo lanza una excepción,
el resultado por defecto es un botón que no hace nada y una persona que no
tiene ni idea de por qué — el informe de error menos depurable que existe.

Dos costumbres lo arreglan, y las dos están en el
[`main.js`](https://github.com/jparisu/hanoi-arena/blob/main/web/js/main.js) de
este repositorio:

```js
// 1. Nada se escapa en silencio.
window.addEventListener("error", (e) => showFatal("Unexpected error", e.error || e.message));
window.addEventListener("unhandledrejection", (e) => showFatal("Unexpected error", e.reason));

// 2. Un paso roto no puede desarmar a los demás.
function step(label, fn) {
  try {
    fn();
    return true;
  } catch (err) {
    showFatal(`Could not set up ${label}`, err);
    return false;
  }
}
```

La segunda es la victoria más sutil. Conectar todos los manejadores en una sola
línea recta significa que una excepción a mitad de camino deja los botones
*posteriores* sin manejador alguno — y esos botones fallan luego de una forma
que no apunta ni de lejos a la causa.

---

## Ejecutarla en local

Sirve la carpeta. No abras el archivo.

```console
$ python -m http.server -d web 8000
# y abre http://localhost:8000
```

Hacer doble clic en `index.html` te da una URL `file://`, y en `file://` el
navegador bloquea `fetch()` por seguridad. Tu página cargará, se verá
correcta, y fallará en silencio al leer cualquiera de sus datos — un fallo
confuso con un arreglo de una línea.

---

**Siguiente:** [Python en el navegador](pyodide.md) — ejecutar tu paquete en el cliente, para no escribir las reglas dos veces.

**También:** [GitHub Pages](../../github/pages.md) · [La página web](../../../game/advanced/web.md)
