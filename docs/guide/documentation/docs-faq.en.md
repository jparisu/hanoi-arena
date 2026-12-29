# FAQ

Common questions about writing, building and publishing documentation. Each
answer links to the page where the topic is covered in full.

??? question "How do I preview the site while writing?"
    ```bash
    pip install -e ".[docs]"
    mkdocs serve
    ```

    It rebuilds and refreshes the browser on every save, at
    <http://127.0.0.1:8000>. See [MkDocs § The two commands](mkdocs.md#the-two-commands).

??? question "My card grid renders as literal HTML and a bullet list. Why?"
    Material's `grid cards` block needs both the `attr_list` and `md_in_html`
    markdown extensions. Without them MkDocs emits a raw `<div>` and reports **no
    warning** — the build stays green while the page is broken. See
    [MkDocs § Markdown extensions](mkdocs.md#markdown-extensions).

??? question "My mermaid diagram shows up as a code block."
    `pymdownx.superfences` needs a `custom_fences` entry for mermaid. Add it to
    `mkdocs.yml`. See [MkDocs § Markdown extensions](mkdocs.md#markdown-extensions).

??? question "My API pages fail on Read the Docs but work locally."
    mkdocstrings needs to find your package to read its docstrings, and the build
    environment is clean. Make sure `python.install` actually installs the project
    (`method: pip`, `path: .`). See
    [Read the Docs § When a build fails](readthedocs.md#when-a-build-fails).

??? question "Can a contributor from a fork get a documentation preview?"
    Yes — Read the Docs builds pull requests from forks and posts a temporary URL
    as a status check. A GitHub Pages deployment cannot do this, because a fork
    PR runs without write permissions. See
    [Read the Docs § Pull request previews](readthedocs.md#pull-request-previews).
