# GitHub Actions

**GitHub Actions** es la automatización integrada en GitHub. Describes trabajos
en archivos YAML dentro de `.github/workflows/`, y GitHub los ejecuta en sus
propias máquinas cuando ocurre algo en el repositorio: un push, un pull request,
una programación horaria, la pulsación de un botón.

Es lo que convierte "las pruebas pasan en mi portátil" en "las pruebas pasan,
demostrablemente, en una máquina limpia, para todas las versiones que decimos
soportar" — que es la única afirmación sobre la que quien revisa puede actuar.

---

## El vocabulario

```mermaid
flowchart LR
    E["evento<br/>push · pull_request · schedule"] --> W["workflow<br/>un archivo .yml"]
    W --> J["job<br/>se ejecuta en un runner"]
    J --> S["step<br/>un comando, o una action"]
```

| Término | Qué es |
| --- | --- |
| **Workflow** | un archivo YAML en `.github/workflows/`. Tiene `name`, un bloque `on:` y uno o más jobs. |
| **Evento** (`on:`) | lo que lo arranca: `push`, `pull_request`, `schedule`, `workflow_dispatch`, `workflow_run`. |
| **Job** | una unidad que se ejecuta en una máquina virtual nueva (`runs-on: ubuntu-latest`). Los jobs corren en paralelo salvo que uno declare `needs:`. |
| **Step** | una cosa dentro de un job: o `run:` (un comando de shell) o `uses:` (una **action** reutilizable, p. ej. `actions/checkout@v7`). |
| **Runner** | la máquina. Los runners Linux de GitHub son gratis para repositorios públicos. |
| **Matriz** | ejecutar el mismo job varias veces con valores distintos — tres versiones de Python, por ejemplo. |
| **Artefacto** | un archivo que un job guarda en GitHub para que lo recoja otro job, o una persona. |
| **Secreto** | un valor cifrado (`${{ secrets.NAME }}`) disponible para los workflows, pero **no** para los disparados desde un fork. |

Tres ajustes aparecen en todos los workflows de este repositorio y conviene
aprenderlos pronto:

- **`permissions:`** — qué puede hacer el `GITHUB_TOKEN` automático. Empieza por
  `contents: read` y concede más solo donde haga falta. Aquí un único job puede
  escribir en el repositorio: el que [publica los resultados](#dos-jobs-cada-uno-con-el-permiso-minimo).
- **`concurrency:`** — una cola con nombre. `cancel-in-progress: true` mata una
  ejecución anterior del mismo grupo cuando arranca otra, que es lo que quieres
  para las pruebas de una rama a la que sigues subiendo cambios.
- **`timeout-minutes:`** — un techo. Sin él, un job colgado consume hasta el
  límite de seis horas de GitHub y no te dice nada útil.

---

## Los workflows de este repositorio

Cinco archivos, cada uno con un disparador y un trabajo distintos.

| Workflow | Se ejecuta cuando | Hace |
| --- | --- | --- |
| [`tests.yml`](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/tests.yml) | cada push a `main`, cada PR | lint, comprobación de tipos, pruebas en 3 versiones de Python y una evaluación rápida |
| [`custom-players.yml`](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/custom-players.yml) | cada PR, y cada push a `main` que toque los bots enviados | comprobar los bots de `players/custom/`, y solo esos |
| [`docs.yml`](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/docs.yml) | cada push a `main`, cada PR | construir este sitio con `--strict` |
| [`evaluation.yml`](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/evaluation.yml) | cada push a `main`, cada lunes, o bajo demanda | evaluar a todos los bots y guardar los resultados en la rama `scores` |
| [`pages.yml`](https://github.com/jparisu/hanoi-arena/blob/main/.github/workflows/pages.yml) | cambios en la web o el código, o al terminar una evaluación | construir la web y desplegarla en Pages |

Los tres primeros **comprueban** y son obligatorios para fusionar un pull request.
Los dos últimos **publican** y solo actúan sobre lo que ya está en `main`.

El YAML de esta página está copiado de esos archivos, sin la mayoría de sus
comentarios. Donde se omite algo más, aparece `# ...`.

---

## Ejecutar las pruebas

El workflow del día a día. Fíjate en la matriz, y en qué está comprobando.

```yaml
name: Tests

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

concurrency:
  group: tests-${{ github.ref }}
  cancel-in-progress: true

jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    strategy:
      matrix:
        python-version: ["3.10", "3.12", "3.14"]
    steps:
      - uses: actions/checkout@v7

      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python-version }}
          cache: pip

      - name: Install
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[dev]"

      - name: Lint (ruff)
        run: ruff check .

      - name: Type check (mypy)
        run: mypy

      - name: Run tests
        run: pytest -q --ignore=tests/test_custom_players.py

      - name: Smoke-run the evaluation
        run: |
          echo "players: []" > "$RUNNER_TEMP/no-custom.yaml"
          hanoi-evaluate --games 1 \
            --custom-manifest "$RUNNER_TEMP/no-custom.yaml" \
            --out "$RUNNER_TEMP/leaderboard-smoke.json"
```

Cuatro decisiones ahí dentro merecen copiarse:

- **La matriz es el suelo, el medio y el techo.** `pyproject.toml` promete
  `requires-python = ">=3.10"`. Probar en 3.10 es lo que hace que esa promesa sea
  cierta; probar en 3.14 es lo que te avisa pronto de que va a dejar de serlo.
- **Los bots enviados se quedan fuera.** Los comprueba
  [su propio workflow](#comprobar-los-bots-enviados). Así, un bot roto no pone en
  rojo los pull requests de los demás.
- **La evaluación de prueba escribe en `$RUNNER_TEMP`**, la carpeta temporal del
  runner. Solo demuestra que el comando arranca y termina; no es la oficial.
- **`--games 1`.** Una partida por nivel basta para una prueba rápida.

---

## Comprobar los bots enviados

Un bot nuevo llega por pull request, y este es el workflow que lo juzga:

```yaml
name: Custom players

on:
  push:
    branches: [main]
    paths:
      - "players/custom/**"
      - "tests/test_custom_players.py"
      - ".github/workflows/custom-players.yml"
  pull_request:
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: custom-players-${{ github.ref }}
  cancel-in-progress: true

jobs:
  custom-players:
    runs-on: ubuntu-latest
    timeout-minutes: 60
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false # this job runs the code of the bots

      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip

      - name: Install
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[dev]"

      - name: Lint the submitted players (ruff)
        run: ruff check players/custom

      - name: Type check the submitted players (mypy)
        run: |
          files=$(find players/custom -name '*.py')
          if [ -n "$files" ]; then mypy $files; else echo "No submitted players."; fi

      - name: Test the submitted players
        run: pytest -q tests/test_custom_players.py

      - name: Smoke-run the evaluation with the submitted players
        run: hanoi-evaluate --games 1 --out "$RUNNER_TEMP/leaderboard-custom.json"
```

`tests/test_custom_players.py` carga los dos manifiestos y exige que cada bot
enviado:

- tenga un **nombre único**. Si ya lo usa otro bot, enviado o incluido en el
  proyecto, la comprobación falla. No distingue mayúsculas: `Greedy` choca con
  `greedy`;
- no importe el solucionador ni otros jugadores;
- juegue todos los niveles de la clasificación sin errores, sin colgarse y sin
  movimientos ilegales. No resolver una partida sí está permitido.

Dos detalles:

- **`persist-credentials: false`.** `actions/checkout` deja guardado el token en
  la máquina para los pasos siguientes. Este job ejecuta código que nadie ha fusionado
  todavía, así que no se le deja nada a mano.
- **No hay nada que editar al añadir un bot.** Las pruebas leen el manifiesto, de
  modo que cada línea nueva queda cubierta sola.

!!! warning "Una comprobación que no es obligatoria no protege"
    Si **Custom players** no está entre las
    [comprobaciones obligatorias](repository-configuration.md#comprobaciones-de-estado-obligatorias),
    se pone en rojo pero el botón de fusión sigue activo.

---

## Construir la documentación

```yaml
name: Docs

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

concurrency:
  group: docs-${{ github.ref }}
  cancel-in-progress: true

jobs:
  build-docs:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v7

      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
          cache: pip

      - name: Install
        run: |
          python -m pip install --upgrade pip
          pip install -e ".[docs]"

      - name: Build (strict)
        run: mkdocs build --strict
```

`--strict` convierte los avisos de MkDocs —un enlace interno roto, una página
ausente del `nav`— en una construcción fallida. Cazarlos en CI es justamente el
objetivo; véase [MkDocs](../documentation/mkdocs.md).

!!! warning "No filtres por rutas una comprobación obligatoria"
    El disparador `pull_request` de aquí **no** está filtrado a `docs/**`, y es
    deliberado.

    Un workflow que es una *comprobación de estado obligatoria* pero no se ejecuta
    deja su check permanentemente en estado "Expected" — y una comprobación
    esperada que nunca llega bloquea la fusión **para siempre**. Un envío de
    jugador toca solo `players/custom/`, así que un filtro `docs/**` aquí haría
    imposible fusionar absolutamente todos esos PR. Ejecutarla siempre sale más
    barato que la confusión.

    Por la misma razón, `custom-players.yml` filtra por rutas su disparador `push`,
    pero no el de `pull_request`.

---

## Evaluar a los bots y guardar los resultados

Este workflow es distinto: no comprueba un cambio, sino que **produce datos** y los
guarda en el repositorio.

```yaml
name: Evaluation

on:
  push:
    branches: [main] # every merged pull request
  schedule:
    - cron: "0 6 * * 1" # every Monday, 06:00 UTC
  workflow_dispatch:
    inputs:
      seed:
        description: "First seed of the random starts (empty: a new one for each run)"
        type: string
        required: false

permissions:
  contents: read

concurrency:
  group: evaluation
  cancel-in-progress: false
```

- **Tres disparadores.** Cada fusión en `main`, para que un bot nuevo aparezca en
  la clasificación; cada lunes, para que haya resultados recientes con otras
  posiciones iniciales; y `workflow_dispatch`, que pone un botón **Run workflow**
  en la pestaña Actions, con una caja de texto por cada `input`.
- **`schedule` usa cron en UTC.** GitHub desactiva los workflows programados en un
  repositorio **sin actividad durante 60 días** — una trampa real para un proyecto
  que se queda en silencio en vacaciones.
- **`cancel-in-progress: false`.** Dos evaluaciones a la vez escribirían los
  resultados al mismo tiempo. La segunda espera.

### Por qué una rama aparte

Los resultados tienen que acabar en algún sitio, y `main` está
[protegida](repository-configuration.md#proteccion-de-ramas-y-rulesets): solo se
entra por pull request, con revisión y comprobaciones. Eso vale también para los
bots. Había tres salidas:

| Opción | Problema |
| --- | --- |
| Que el workflow haga commit en `main` | hay que darle permiso para saltarse la protección, justo lo que la protección evita. Además, el historial se llena de commits de datos. |
| Que abra un pull request con los resultados | alguien tiene que fusionarlo cada semana. Si nadie lo hace, la clasificación se queda vieja. |
| **Que haga commit en otra rama** | ninguno de los dos: `main` sigue cerrada y nadie tiene que intervenir. |

Este repositorio usa la tercera. La rama se llama **`scores`** y contiene solo los
resultados: `leaderboard.json` y un `README.md` de dos líneas. No comparte historial
con `main`, nunca se fusiona y nadie la edita a mano. A cambio, su historial es el de
la clasificación: un commit por evaluación.

`main`, por su parte, nunca contiene resultados: la carpeta `results/` está en el
`.gitignore`.

### Dos jobs, cada uno con el permiso mínimo

Evaluar a los bots es ejecutar código que han escrito otras personas. Guardar los
resultados necesita permiso de escritura. **Las dos cosas no deben ocurrir en el
mismo job**: un bot malicioso podría usar ese permiso para cambiar el repositorio.

```mermaid
flowchart LR
    E["job evaluate<br/>ejecuta los bots<br/>solo lectura"] -->|"artefacto<br/>leaderboard.json"| P["job publish<br/>no ejecuta los bots<br/>puede escribir"]
    P -->|commit| S[("rama scores")]
```

El primero ejecuta los bots y no puede escribir:

```yaml
jobs:
  evaluate:
    runs-on: ubuntu-latest
    timeout-minutes: 350
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false

      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"

      - name: Install
        run: |
          python -m pip install --upgrade pip
          pip install -e .

      - name: Evaluate every bot
        env:
          SEED: ${{ inputs.seed }}
        run: |
          hanoi-evaluate --seed "${SEED:-$((GITHUB_RUN_NUMBER * 100))}" \
            --out results/leaderboard.json

      - uses: actions/upload-artifact@v4
        with:
          name: leaderboard
          path: results/leaderboard.json
          if-no-files-found: error
```

El segundo puede escribir y no ejecuta nada del proyecto. Ni siquiera lo descarga:
solo recibe el archivo de resultados.

```yaml
jobs:
  # ...
  publish:
    needs: evaluate
    # A manual run on another branch evaluates that branch, but publishes nothing.
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      contents: write
    steps:
      - uses: actions/download-artifact@v4
        with:
          name: leaderboard

      - name: Commit the results to the branch scores
        # A push made with this token starts no workflow, so there is no loop.
        env:
          REMOTE: https://x-access-token:${{ github.token }}@github.com/${{ github.repository }}.git
        run: |
          git init --quiet --initial-branch scores scores
          cd scores
          git remote add origin "$REMOTE"
          # The first time there is no such branch: the commit below starts it.
          branch=$(git ls-remote origin refs/heads/scores)
          if [ -n "$branch" ]; then
            git fetch --quiet --depth 1 origin refs/heads/scores
            git reset --soft FETCH_HEAD
          fi
          # Only what is added here is in the commit, so the branch holds two files.
          mv ../leaderboard.json .
          echo "# Scores of Hanoi Arena" > README.md
          echo "Written by the Evaluation workflow of the main branch. Do not edit." >> README.md
          git add leaderboard.json README.md
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git commit --quiet --allow-empty -m "chore(scores): evaluate $GITHUB_SHA"
          git push --quiet origin HEAD:refs/heads/scores
```

Es el principio de **mínimo privilegio**: cada pieza tiene solo el permiso que
necesita, y durante el menor tiempo posible. Los detalles que lo hacen funcionar:

- **`permissions` va en el job.** El bloque general del workflow da `contents: read`;
  solo `publish` lo amplía.
- **`needs: evaluate`** hace que `publish` espere, y que no se ejecute si la
  evaluación falla. Una evaluación rota no borra los resultados buenos.
- **`if: github.ref == 'refs/heads/main'`** permite probar el workflow a mano desde
  otra rama sin publicar nada.
- **El artefacto es el único puente.** Cada job tiene su propia máquina, así que un
  archivo solo pasa de uno a otro si se sube y se descarga.
- **Los `inputs` pasan por `env:`.** Escribir `${{ inputs.seed }}` directamente
  dentro de `run:` pega ese texto en el script, y quien lo escriba podría colar un
  comando.
- **`git reset --soft FETCH_HEAD`** coloca el commit nuevo detrás del último de la
  rama, sin traer sus archivos. Así se conserva el historial.
- **`timeout-minutes: 350` es un cálculo, no una suposición.** Cada partida tiene un
  límite de 30 s. En el peor caso, un bot gasta 30 s en cada una de sus 56 partidas:
  28 minutos. Casi seis horas, el máximo de GitHub, dan para 12 bots así, y uno normal
  tarda unos segundos.

!!! danger "Nunca escribas un marcador de omisión de CI en un commit automático"
    Poner `[skip ci]` en un mensaje de commit suprime los workflows de `push` y
    `pull_request` de ese commit, **todos**, no solo el que tenías en mente. Basta
    con que el texto aparezca en el mensaje, aunque sea para hablar de él. Por eso
    el mensaje de aquí es un simple `chore(scores): evaluate` y el commit evaluado.

---

## Desplegar la web — y la trampa que tiene

```yaml
name: Pages

on:
  push:
    branches: [main]
    paths:
      - "web/**"
      - "src/**"
      - "players/**"
      - "scripts/build_web.py"
      - ".github/workflows/pages.yml"

  workflow_run:
    workflows: ["Evaluation"]
    types: [completed]

  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: false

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

Los resultados están en otra rama, así que `main` por sí sola no basta para montar
la web. El paso **Fetch the latest scores** trae `leaderboard.json` de `scores`, y
`build_web.py` lo copia junto a la página. Si la rama todavía no existe, la web se
despliega igual, sin clasificación.

Queda una pregunta: ¿cómo se entera Pages de que hay resultados nuevos? Lo natural
sería un disparador `push` sobre la rama `scores`. **No funcionaría**, y la razón es
el dato más útil sobre GitHub Actions de toda esta página:

!!! warning "Un commit hecho con `GITHUB_TOKEN` no genera evento `push`"
    GitHub no arranca workflows de `push` para los commits subidos con el
    `GITHUB_TOKEN` por defecto. Es la forma de evitar bucles infinitos: un workflow
    que hiciera commit se dispararía a sí mismo eternamente.

    La salida documentada es **`workflow_run`**: reaccionar a que el *workflow*
    Evaluation termine, y no a su commit.

El recorrido completo, desde que se fusiona un bot hasta que se ve en la web:

```mermaid
flowchart LR
    M["merge a main"] --> E["workflow<br/>Evaluation"]
    E -->|commit| S[("rama scores")]
    E -->|workflow_run| P["workflow<br/>Pages"]
    S -->|git fetch| P
    P --> W["la web, con la<br/>clasificación nueva"]
```

Tres detalles más:

- **El guardián `if:`** evita desplegar cuando la evaluación ha fallado, porque no
  hay nada nuevo. Los disparadores que no son `workflow_run` no llevan conclusión,
  así que siempre pasan la condición.
- **`cancel-in-progress: false`**, siguiendo la propia guía de Pages de GitHub:
  cancelar a mitad de publicación puede dejar un despliegue a medio aplicar. Mejor
  encolar que cancelar.
- **`workflow_run` busca por nombre.** El texto `"Evaluation"` tiene que coincidir con
  el `name:` de `evaluation.yml`. Si renombras uno y no el otro, no hay ningún error:
  simplemente la web deja de actualizarse.

---

## Mantener las actions al día

`.github/dependabot.yml` pide a GitHub que abra un pull request cuando una action
o una dependencia tiene versión nueva:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: "/"
    schedule:
      interval: monthly
    commit-message:
      prefix: "chore(ci)"
    labels: [dependencies]
    groups:
      actions:
        patterns: ["*"]

  # ...
```

Agrupar las subidas en un PR al mes es la diferencia entre un recordatorio útil y
un flujo de ruido que aprendes a ignorar.

---

## Leer una ejecución fallida

1. El PR muestra una ✗ roja. Pulsa **Details**.
2. Elige el job fallido en la columna izquierda; el paso que falló ya viene
   desplegado.
3. Lee el **primer** error, no el último. Todo lo posterior suele ser
   consecuencia.
4. Reprodúcelo en local con el comando exacto del paso — `pytest -q`,
   `ruff check .`, `mkdocs build --strict`. Son los mismos comandos a propósito.
   Si falla **Custom players**, es `pytest -q tests/test_custom_players.py`.
5. **Re-run jobs**, arriba a la derecha, es para infraestructura genuinamente
   inestable, no para confiar en que un fallo real desaparezca.

---

**Siguiente:** [GitHub Pages](pages.md) — dónde publica el workflow de Pages.

**También:** [Configuración del repositorio](repository-configuration.md) · [Tests](../python-library/testing.md)
