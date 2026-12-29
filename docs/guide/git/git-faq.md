# Preguntas frecuentes

Preguntas y dudas habituales sobre Git. Cada respuesta enlaza a la página donde el
tema se trata en detalle.

??? question "Ejecuté `git commit` y se abrió un editor lleno de texto. ¿Qué pasó?"
    Hiciste un commit sin mensaje (`-m`), así que Git abrió tu editor por defecto
    para escribir uno. Escribe un mensaje corto en la primera línea, guarda y
    cierra el editor. Si es **Vim** y te has quedado atascado, pulsa `Esc`, luego
    escribe `:wq` y pulsa Enter para guardar y salir. Para evitar esto, haz
    siempre el commit con `git commit -m "tu mensaje"`.

??? question "¿Qué es un conflicto de fusión y he roto algo?"
    No has roto nada. Un conflicto ocurre cuando dos ramas cambiaron las **mismas
    líneas** de un archivo y Git no puede decidir qué versión conservar, así que
    te pregunta. Edita el archivo, quita los marcadores `<<<<<<<`, `=======`,
    `>>>>>>>`, deja el texto que quieras, y luego haz `git add` y commit. El
    [Ejemplo](example.md#5-fusionar-la-rama-de-vuelta-y-resolver-un-conflicto) lo
    muestra paso a paso.

??? question "Confirmé por accidente un archivo que debería estar ignorado. ¿Y ahora?"
    Añádelo al `.gitignore`, luego deja de rastrearlo con `git rm --cached
    <archivo>` y haz commit. El archivo se queda en tu disco pero sale del
    repositorio. Véase [Comandos § .gitignore](commands.md#el-archivo-gitignore).

??? question "¿Es seguro borrar una rama después de fusionarla?"
    Sí. Una vez fusionada una rama, sus commits siguen viviendo en la rama de
    destino, así que `git branch -d <rama>` solo elimina el puntero, no el
    historial. Véase el
    [Ejemplo](example.md#5-fusionar-la-rama-de-vuelta-y-resolver-un-conflicto).
