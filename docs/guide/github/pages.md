# GitHub Pages

**GitHub Pages** sirve archivos estáticos de un repositorio como un sitio web
público, gratis, en `https://<usuario>.github.io/<repositorio>/`. Sin servidor,
sin base de datos, sin factura.

Este repositorio lo usa para la página jugable —
[jparisu.github.io/hanoi-arena](https://jparisu.github.io/hanoi-arena) — mientras que
la documentación que estás leyendo se publica aparte en
[Read the Docs](../documentation/readthedocs.md). Dos artefactos, dos servicios,
un repositorio.

---

## Qué significa "estático", y por qué basta

Pages sirve HTML, CSS, JavaScript, imágenes y JSON. No ejecuta código en el
servidor. Cualquier cosa dinámica tiene que ocurrir en el navegador de quien
visita.

Suena limitante hasta que te fijas en cuánto cabe dentro. La página de Hanoi Arena
ejecuta el **Python real** del proyecto —el motor del juego y todos los bots— en el
navegador a través de [Pyodide](https://pyodide.org), una compilación de CPython
a WebAssembly. La clasificación es un `fetch()` de un archivo JSON que está al lado
de la página: cada despliegue lo trae de la rama `scores`, donde lo guarda el
[workflow Evaluation](actions.md#evaluar-a-los-bots-y-guardar-los-resultados). Nada
se sirve dinámicamente y, aun así, nada se reimplementa.

La regla práctica: si tu sitio puede ser una carpeta de archivos, Pages es la
respuesta correcta más simple.

---

## Activarlo

**Settings → Pages**. La única decisión es **Source**:

| Source | Significa |
| --- | --- |
| **Deploy from a branch** | Pages sirve lo que haya en una rama (clásicamente `gh-pages`, o `/docs` en `main`). |
| **GitHub Actions** | un workflow construye el sitio y lo sube como artefacto; Pages lo sirve. |

Elige **GitHub Actions**. Es lo que esperan las actions modernas de despliegue,
mantiene los archivos generados completamente fuera del repositorio y permite que
el sitio se *construya* —empaquetado, compilado, ensamblado— en lugar de
subirse a mano.

!!! warning "Este ajuste no está en ningún archivo"
    La elección entre rama y Actions vive en la configuración del repositorio, no
    en el YAML. Un workflow correcto desplegando en un repositorio que sigue
    puesto en "deploy from a branch" falla con un error (`Get Pages site failed`)
    que no menciona la causa. Si un despliegue de Pages falla sin motivo visible,
    comprueba esto primero.

---

## Cómo funciona un despliegue de Pages

Tres piezas, en este orden:

```mermaid
flowchart LR
    A["un workflow construye<br/>el sitio en una carpeta"] --> B["upload-pages-artifact<br/>empaqueta la carpeta"]
    B --> C["deploy-pages<br/>la publica"]
    C --> D["https://usuario.github.io/repo"]
```

El bloque de permisos es lo que lo hace legal:

```yaml
permissions:
  contents: read      # para descargar el repositorio
  pages: write        # para publicar
  id-token: write     # para demostrarle a Pages que esta ejecución es quien dice
```

Y los dos jobs:

```yaml
jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    if: >-
      github.event_name != 'workflow_run' ||
      github.event.workflow_run.conclusion == 'success'
    steps:
      - uses: actions/checkout@v7
        with:
          ref: main

      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"

      - name: Fetch the latest scores
        run: |
          branch=$(git ls-remote origin refs/heads/scores)
          if [ -n "$branch" ]; then
            git fetch --quiet --depth 1 origin refs/heads/scores
            mkdir -p results
            git show FETCH_HEAD:leaderboard.json > results/leaderboard.json
          else
            echo "No scores yet: the first Evaluation run will create them."
          fi

      - name: Assemble web assets
        run: python scripts/build_web.py

      - name: Upload Pages artifact
        uses: actions/upload-pages-artifact@v5
        with:
          path: web

  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v5
```

Separar construcción y despliegue no es ceremonia: `needs: build` garantiza que no
se publique nada de una construcción fallida, y si falla solo la publicación se
puede repetir ese job sin volver a construir.

El paso **Fetch the latest scores** es propio de este proyecto: los resultados viven
en la rama `scores` y no en `main`. El motivo está en
[GitHub Actions](actions.md#por-que-una-rama-aparte). Si tu sitio no publica datos
generados, no lo necesitas.

**`concurrency: { group: pages, cancel-in-progress: false }`** va en el workflow.
Cancelar un despliegue a medias puede dejar el sitio a medio aplicar, así que las
ejecuciones se encolan en vez de interrumpirse.

---

## Cuando el sitio no se vuelve a desplegar

Dos causas explican casi todos los casos.

**Un filtro de rutas que nunca coincide.** `on: push: paths:` solo se dispara
cuando cambia alguna de esas rutas. Añade el propio archivo del workflow a la
lista, o no podrás arreglar el workflow editándolo.

**Un commit hecho por un workflow.** GitHub no genera evento `push` para un commit
subido con el `GITHUB_TOKEN` por defecto, así que un disparador `push:` no puede
verlo. Los resultados nuevos llegan justamente así, con un commit automático en la
rama `scores`. Por eso el workflow de Pages de este repositorio también escucha a que
termine el workflow Evaluation:

```yaml
  workflow_run:
    workflows: ["Evaluation"]
    types: [completed]
```

La historia completa está en
[GitHub Actions](actions.md#desplegar-la-web-y-la-trampa-que-tiene).

---

## Los pull requests no pueden desplegar

Un workflow disparado por un pull request **desde un fork** se ejecuta sin
secretos y sin permisos de escritura, porque el código que ejecutaría lo controla
quien abrió el PR. De ahí se sigue que un PR de fork no puede publicar en Pages, y
no hay que esperar que lo haga. Aquí ni siquiera se intenta: `pages.yml` no tiene
disparador `pull_request`, así que la web solo muestra lo que está en `main`.

Consecuencias prácticas:

- Revisa el cambio **construyéndolo en local**, no buscando un enlace de
  previsualización: `python scripts/build_web.py` y después
  `python -m http.server -d web 8000`, o `mkdocs serve` para un cambio de
  documentación.
- Todo lo que deba verificarse antes de fusionar va en una comprobación que *sí*
  pueda ejecutarse en un PR de fork —las pruebas, la construcción estricta de la
  documentación— y no en el despliegue.

---

## Publicar un sitio propio

La versión mínima: sube un `index.html`, pon Source en una rama, listo. La versión
que merece la pena aprender:

1. Pon las fuentes del sitio en el repositorio (`web/`, o `docs/` para MkDocs).
2. Escribe un workflow que lo **construya** en una carpeta.
3. Sube esa carpeta con `upload-pages-artifact` y publícala con `deploy-pages`.
4. Pon **Settings → Pages → Source** en **GitHub Actions**.
5. Añade la URL resultante al panel "About" del repositorio para que se encuentre.

!!! tip "Los archivos generados no van en Git"
    Este repositorio ignora `web/py.zip` y `web/leaderboard.json`: los dos los
    ensambla `scripts/build_web.py` durante el despliegue. Versionar la salida de
    una construcción convierte cada reconstrucción en un diff y cada fusión en un
    conflicto.

---

**Siguiente:** [Librería Python](../python-library/index.md) — convertir tu código en un paquete instalable.

**También:** [GitHub Actions](actions.md) · [Read the Docs](../documentation/readthedocs.md) · [La página web](../../game/advanced/web.md)
