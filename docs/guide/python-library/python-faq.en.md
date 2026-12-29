# FAQ

Common questions about building, installing and testing the Python library. Each
answer links to the page where the topic is covered in full.

??? question "How do I install the library in a Google Colab notebook?"
    Install it straight from GitHub in a cell, then import it:

    ```python
    !pip install git+https://github.com/jparisu/hanoi-arena.git
    import hanoiarena
    ```

    That installs the engine, not the players: to use them you also need a clone.
    See [Installation and usage](installation-and-usage.md#use-it-in-a-notebook).

??? question "What does `pip install -e \".[dev]\"` mean?"
    `-e` installs the package in **editable** mode (a link to your source, so
    edits take effect immediately), and `.[dev]` also installs the `dev` extra
    (`pytest`, `ruff`, `mypy`). It is the standard setup for *developing* the
    library. See
    [Installation and usage § Install locally](installation-and-usage.md#install-locally).

??? question "I installed a new version in a notebook but nothing changed. Why?"
    Python caches imported modules for the session. After installing a new
    version, **restart the runtime** (Runtime → Restart) so the new code is
    loaded. See [Installation and usage](installation-and-usage.md#use-it-in-a-notebook).
