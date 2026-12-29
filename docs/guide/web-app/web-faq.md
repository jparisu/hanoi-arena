# Preguntas frecuentes

Dudas habituales sobre poner una aplicación web en línea. Cada respuesta enlaza
con la página donde el tema se trata a fondo.

??? question "¿Necesito comprar un dominio o un servidor?"
    No. [GitHub Pages](../github/pages.md) y
    [Streamlit Community Cloud](streamlit/cloud.md) son gratuitos, los dos te
    dan una URL pública y los dos bastan para este proyecto. Un dominio propio
    es opcional y no cambia nada técnicamente.

??? question "¿Por qué mi sitio de GitHub Pages da un 404?"
    Cuatro causas habituales, en el orden en que conviene mirarlas: Pages no
    está activado (**Settings → Pages**); el **Source** apunta a una rama que
    no tiene ningún sitio dentro; el workflow de despliegue no se ha ejecutado
    o ha fallado —mira la pestaña **Actions**—; o el sitio está ahí pero tus
    enlaces son absolutos (`/style.css`) y el sitio se sirve desde un
    subdirectorio (`/tu-repo/`). Usa enlaces relativos. Mira
    [GitHub Pages](../github/pages.md#cuando-el-sitio-no-se-vuelve-a-desplegar).

??? question "Mi página funciona al hacer doble clic en `index.html` pero no publicada — o al revés."
    Estás comparando `file://` con `http://`, y no son el mismo entorno. En
    `file://` el navegador bloquea `fetch()`, así que todo lo que cargue JSON o
    fragmentos de HTML falla en silencio. Prueba siempre con un servidor de
    verdad: `python -m http.server -d web 8000`. Mira
    [HTML, CSS y JavaScript](static-web/html-js.md#ejecutarla-en-local).

??? question "He subido un arreglo y la página publicada sigue mostrando la versión antigua."
    O el despliegue no ha terminado —mira la pestaña **Actions**— o tu
    navegador está cacheando. Recarga forzando (`Ctrl`+`Shift`+`R`) y añade
    `{ cache: "no-store" }` a cualquier `fetch()` de un archivo que actualice
    tu workflow.

??? question "Mi aplicación de Streamlit reinicia el tablero en cada clic."
    Estás guardando la partida en una variable normal. Streamlit reejecuta el
    script entero en cada interacción, así que solo sobrevive
    `st.session_state`. Protege la inicialización con
    `if "state" not in st.session_state:`. Mira
    [Conservar el estado entre reejecuciones](streamlit/building.md#conservar-el-estado-entre-reejecuciones).

??? question "¿Puedo usar React, Vue o Svelte?"
    Nada te lo impide, pero traen un paso de compilación, un `node_modules` y
    una segunda cadena de herramientas a un proyecto cuyo lenguaje real es
    Python — y nada de eso es lo que se evalúa. HTML, CSS y JavaScript planos
    escalan perfectamente bien para la interfaz de un juego; la página de este
    repositorio tiene unas 2.000 líneas y ningún paso de compilación de
    JavaScript.

??? question "¿Puede la página guardar la puntuación de quien juega y compararla con la de los demás?"
    No sin un servidor. Todas las opciones de esta sección ejecutan la partida
    o en un navegador o en un proceso; no hay nada que reúna los resultados de
    visitantes distintos. La práctica pide que una persona pueda jugar una partida
    completa y que se publique la clasificación de los **bots**, y las dos cosas
    caben de sobra. Un récord personal se puede guardar en `localStorage`.

??? question "Mi despliegue funciona pero el pull request de un fork no publica una vista previa. ¿Está roto?"
    No, es deliberado. Un workflow lanzado por un fork se ejecuta sin secretos
    y sin permisos de escritura, porque quien abre el PR controla el código que
    se ejecutaría. Revisa el cambio construyéndolo en local. Mira
    [Los pull requests no pueden desplegar](../github/pages.md#los-pull-requests-no-pueden-desplegar).
