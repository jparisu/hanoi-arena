# Preguntas frecuentes

Dudas habituales sobre escribir, construir y publicar documentación. Cada
respuesta enlaza a la página donde el tema se trata por completo.

??? question "¿Cómo previsualizo el sitio mientras escribo?"
    ```bash
    pip install -e ".[docs]"
    mkdocs serve
    ```

    Reconstruye y refresca el navegador cada vez que guardas, en
    <http://127.0.0.1:8000>. Véase
    [MkDocs § Los dos comandos](mkdocs.md#los-dos-comandos).

??? question "Mi cuadrícula de tarjetas sale como HTML literal y una lista. ¿Por qué?"
    El bloque `grid cards` de Material necesita las extensiones `attr_list` y
    `md_in_html`. Sin ellas MkDocs emite un `<div>` en bruto y **no informa de
    ningún aviso** — la construcción sigue en verde mientras la página está rota.
    Véase [MkDocs § Extensiones de Markdown](mkdocs.md#extensiones-de-markdown).

??? question "Mi diagrama mermaid aparece como un bloque de código."
    `pymdownx.superfences` necesita una entrada `custom_fences` para mermaid.
    Añádela a `mkdocs.yml`. Véase
    [MkDocs § Extensiones de Markdown](mkdocs.md#extensiones-de-markdown).

??? question "Mis páginas de API fallan en Read the Docs pero salen bien en local."
    mkdocstrings necesita encontrar tu paquete para leer sus docstrings, y el
    entorno de construcción está limpio. Asegúrate de que `python.install` instala realmente
    el proyecto (`method: pip`, `path: .`). Véase
    [Read the Docs § Cuando una construcción falla](readthedocs.md#cuando-una-construccion-falla).

??? question "¿Puede quien contribuye desde un fork obtener una previsualización?"
    Sí — Read the Docs construye los pull requests venidos de forks y publica una
    URL temporal como comprobación de estado. Un despliegue de GitHub Pages no
    puede hacerlo, porque un PR de fork se ejecuta sin permisos de escritura.
    Véase
    [Read the Docs § Previsualizaciones de pull request](readthedocs.md#previsualizaciones-de-pull-request).
