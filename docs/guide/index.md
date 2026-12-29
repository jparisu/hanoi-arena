# Guía

Las herramientas con las que se construye y se publica un proyecto como este: el
control de versiones, el trabajo colaborativo en GitHub, el empaquetado y las
pruebas en Python, la aplicación web que la gente abre de verdad, y el sitio de
documentación.

Nada de esto es específico de las Torres de Hanói: los mismos pasos valen para el
juego que construya tu equipo.

---

## Empieza aquí

<div class="grid cards" markdown>

- :material-format-list-checks:{ .lg .middle } **[Guía paso a paso](step-by-step.md)**

    ---

    Todo el proyecto, desde un repositorio vacío hasta una clasificación de bots
    publicada, como una única lista ordenada de tareas. Cada tarea dice qué hacer,
    qué requisito del enunciado cumple, dónde se explica la técnica y qué resultado
    deberías poder ver al terminar.

    **Si no sabes por dónde empezar, empieza aquí.**

</div>

---

## Las cinco secciones

```mermaid
flowchart LR
    G["1 · Git"] --> H["2 · GitHub"]
    H --> P["3 · Python"]
    P --> W["4 · Web"]
    W --> D["5 · Docs"]
```

<div class="grid cards" markdown>

- :material-source-branch:{ .lg .middle } **[1 · Git](git/index.md)**

    ---

    Control de versiones: cómo funciona, los comandos que necesitas y cómo
    deshacer cambios.

- :material-github:{ .lg .middle } **[2 · GitHub](github/index.md)**

    ---

    El flujo colaborativo: pull requests, revisiones, Actions, protección del
    repositorio, Pages.

- :material-language-python:{ .lg .middle } **[3 · Librería Python](python-library/index.md)**

    ---

    Empaquetado, estructura, diseño de la API, instalación y pruebas.

- :material-web:{ .lg .middle } **[4 · Aplicación web](web-app/index.md)**

    ---

    Ponerle cara al proyecto: [Streamlit](web-app/streamlit/index.md) o una
    [página estática](web-app/static-web/index.md), y dónde se aloja cada una.

- :material-book-open-page-variant:{ .lg .middle } **[5 · Documentación](documentation/index.md)**

    ---

    Documentación que vive en el repositorio, construida con MkDocs y publicada
    en Read the Docs.

</div>

!!! tip "No hace falta leerlas en orden"
    Las secciones son en gran medida independientes. Léelas en orden si empiezas
    de cero; salta directamente a [Librería Python](python-library/index.md) o a
    [Documentación](documentation/index.md) si ya conoces Git y GitHub.

---

## Qué página ayuda con cada requisito

Los requisitos son los del enunciado de la práctica, publicado en Canvas, que es el
que vale. Las tareas son las de la [guía paso a paso](step-by-step.md).

| Requisito | Qué pide | Tareas | Dónde se explica |
| --- | --- | --- | --- |
| **1.1** | el juego como librería de Python, jugable desde código | T0.2, T1.1 a T1.7 | [Librería Python](python-library/index.md) |
| **1.2** | una web donde jugar una partida completa | T4.2 a T4.5 | [Aplicación web](web-app/index.md) |
| **1.3** | la web, publicada en una URL | T4.1, T4.5 | [Alojamiento](web-app/hosting.md) · [GitHub Pages](github/pages.md) |
| **2.1** | una API pública para escribir bots | T2.1 a T2.4 | [API](python-library/api.md) |
| **2.2** | tests automáticos para los bots nuevos | T2.4, T2.5 | [Tests](python-library/testing.md) · [GitHub Actions](github/actions.md) |
| **2.3** | documentación publicada, con referencia y tutorial | T0.5, T2.6 | [Documentación](documentation/index.md) |
| **3.1** | un bot propio | T3.1 a T3.4 | [Guía paso a paso](step-by-step.md) |
| **3.2** | un bot para el juego de otro equipo | T3.5 | [Pull requests](github/pull-requests.md) |
| **3.3** | un bot externo revisado y fusionado | T3.6 | [Pull requests](github/pull-requests.md) |
| **4.1** | una clasificación con todos los bots | T3.3, T5.1 a T5.3 | [La evaluación](../game/advanced/evaluation.md) |
| **4.2** | la clasificación se publica y se actualiza sola | T5.4, T5.5 | [GitHub Actions](github/actions.md) · [GitHub Pages](github/pages.md) |
| **5.1** | un repositorio público y ordenado | T0.1, T6.1 | [Primeros pasos](github/first-steps.md) · [Organización](python-library/organization.md) |
| **5.2** | ramas, pull requests y `main` protegida | T0.3 | [Flujo de trabajo](github/workflow.md) · [Configuración del repositorio](github/repository-configuration.md) |
| **5.3** | tests que se ejecutan en cada pull request | T0.4, T1.6 | [Tests](python-library/testing.md) · [GitHub Actions](github/actions.md) |

---

## Este repositorio es el ejemplo

Los archivos y los workflows que muestra la guía son los de este repositorio, a
veces recortados. Cuando un fragmento es solo una ilustración, la página lo dice. La
sección [El juego](../game/index.md) documenta el resultado.

!!! warning "Úsalo como guía, no como plantilla"
    No copies la estructura entera. Tu equipo tiene que entender la de su propio
    proyecto y ser capaz de defenderla.

| La guía explica | Puedes verlo funcionando en |
| --- | --- |
| [`pyproject.toml` y la estructura `src/`](python-library/organization.md) | [`pyproject.toml`](https://github.com/jparisu/hanoi-arena/blob/main/pyproject.toml) |
| [Diseñar una API pública](python-library/api.md) | [El juego → API de jugador](../game/upload-a-bot/player-api.md) |
| [Escribir pruebas](python-library/testing.md) | [`tests/test_players.py`](https://github.com/jparisu/hanoi-arena/blob/main/tests/test_players.py) |
| [Pull requests y sus plantillas](github/pull-requests.md) | [`.github/PULL_REQUEST_TEMPLATE/`](https://github.com/jparisu/hanoi-arena/tree/main/.github/PULL_REQUEST_TEMPLATE) |
| [GitHub Actions](github/actions.md) | [`.github/workflows/`](https://github.com/jparisu/hanoi-arena/tree/main/.github/workflows) |
| [GitHub Pages](github/pages.md) y una [web estática](web-app/static-web/index.md) | [el juego en vivo](https://jparisu.github.io/hanoi-arena) |
| [MkDocs](documentation/mkdocs.md) y [Read the Docs](documentation/readthedocs.md) | este sitio |
