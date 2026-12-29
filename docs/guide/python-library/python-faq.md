# Preguntas frecuentes

Preguntas habituales sobre construir, instalar y probar la librería de Python.
Cada respuesta enlaza a la página donde el tema se trata en detalle.

??? question "¿Cómo instalo la librería en un notebook de Google Colab?"
    Instálala directamente desde GitHub en una celda, luego impórtala:

    ```python
    !pip install git+https://github.com/jparisu/hanoi-arena.git
    import hanoiarena
    ```

    Eso instala el motor, no los jugadores: para usarlos hace falta además un clon.
    Véase [Instalación y uso](installation-and-usage.md#usarlo-en-un-notebook).

??? question "¿Qué significa `pip install -e \".[dev]\"`?"
    `-e` instala el paquete en modo **editable** (un enlace a tu código fuente, de
    modo que las ediciones surten efecto de inmediato), y `.[dev]` instala además
    el extra `dev` (`pytest`, `ruff`, `mypy`). Es la configuración estándar para
    *desarrollar* la
    librería. Véase
    [Instalación y uso § Instalar en local](installation-and-usage.md#instalar-en-local).

??? question "Instalé una nueva versión en un notebook pero nada cambió. ¿Por qué?"
    Python cachea los módulos importados durante la sesión. Tras instalar una nueva
    versión, **reinicia el entorno de ejecución** (Runtime → Restart) para que se
    cargue el código nuevo. Véase
    [Instalación y uso](installation-and-usage.md#usarlo-en-un-notebook).
