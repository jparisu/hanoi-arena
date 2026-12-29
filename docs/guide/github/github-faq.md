# Preguntas frecuentes

Dudas habituales sobre GitHub y el flujo de trabajo colaborativo. Cada respuesta
enlaza a la página donde el tema se trata por completo.

??? question "¿Hay que pagar para usar GitHub?"
    No. Una cuenta gratuita cubre todo lo de esta guía: repositorios públicos *y*
    privados, colaboradores ilimitados, GitHub Actions y GitHub Pages. Los planes
    de pago añaden límites mayores y funciones de organización que aquí no
    necesitarás.

??? question "Git me pide una contraseña al hacer push y la de GitHub no funciona. ¿Por qué?"
    GitHub dejó de aceptar contraseñas de cuenta para operaciones de Git. Haz push
    por HTTPS usando un **Personal Access Token** en lugar de la contraseña, o
    configura una **clave SSH**. Véase
    [Primeros pasos § Crear una cuenta](first-steps.md#crear-una-cuenta).

??? question "Una comprobación de mi pull request está en rojo. ¿Qué hago?"
    Abre la comprobación fallida en la pestaña **Actions** y lee su registro:
    indica exactamente qué falló. Cada comprobación es un comando que puedes
    ejecutar en local (`ruff check .`, `mypy`, `pytest -q`,
    `mkdocs build --strict`); arregla el problema, vuelve a subir y la
    comprobación se repite. Véase
    [GitHub Actions § Leer una ejecución fallida](actions.md#leer-una-ejecucion-fallida).

??? question "La comprobación `custom-players` está en rojo y mi bot funciona. ¿Por qué?"
    Mira primero el nombre: si `get_name` devuelve uno que ya usa otro bot, enviado o
    incluido en el proyecto, la comprobación falla aunque solo cambien las mayúsculas.
    También falla si el bot importa el solucionador u otro jugador. En local:
    `pytest -q tests/test_custom_players.py`. Véase
    [GitHub Actions § Comprobar los bots enviados](actions.md#comprobar-los-bots-enviados).

??? question "Mi comprobación dice 'Expected' y nunca se ejecuta, así que no puedo fusionar."
    Un workflow marcado como comprobación **obligatoria** pero filtrado por
    `paths:` no se ejecuta en un pull request que no toque esas rutas — y una
    comprobación obligatoria que nunca llega bloquea la fusión para siempre.
    Quita el filtro del disparador `pull_request`. Véase
    [Configuración del repositorio § Comprobaciones de estado obligatorias](repository-configuration.md#comprobaciones-de-estado-obligatorias).

??? question "Abrí un pull request pero no se desplegó nada. ¿Por qué?"
    Un pull request **desde un fork** se ejecuta con un token de solo lectura y
    sin secretos, así que no puede publicar nada. Las pruebas y la construcción de
    la documentación sí se ejecutan; simplemente no hay despliegue. Véase
    [GitHub Pages § Los pull requests no pueden desplegar](pages.md#los-pull-requests-no-pueden-desplegar).

??? question "La evaluación semanal ha dejado de ejecutarse sola. ¿Qué ha pasado?"
    GitHub desactiva los disparadores `schedule:` en un repositorio sin actividad
    durante 60 días. Reactiva el workflow desde la pestaña Actions. Véase
    [GitHub Actions § Evaluar a los bots](actions.md#evaluar-a-los-bots-y-guardar-los-resultados).
