# Referencia de la API

Los nombres públicos del paquete `hanoiarena`, **generados desde el código fuente**
por [mkdocstrings](https://mkdocstrings.github.io/) cada vez que se construye este
sitio. Si cambia un docstring, cambia esta página.

!!! info "Estos bloques están en inglés"
    Salen directamente de los docstrings del paquete, que están escritos en
    inglés. El texto que los rodea sí está traducido.

| Módulo | ¿Puede usarlo un bot enviado? |
|---|---|
| [`hanoiarena.game`](#el-juego) | sí |
| [`hanoiarena.levels`](#los-niveles) | sí |
| [`hanoiarena.player`](#el-contrato-del-jugador) | sí |
| [`hanoiarena.registry` y `hanoiarena.manifest`](#el-registro) | no lo necesita |
| [`hanoiarena.evaluation`](#la-evaluacion) | **no** |
| [`hanoiarena.solver`](#el-solucionador) | **no** |

---

## El juego

El estado y las reglas, como funciones puras.

::: hanoiarena.game.State
    options:
      show_signature: false
      members: [discs, to_dict]

::: hanoiarena.game.new_state
    options:
      show_signature: false

::: hanoiarena.game
    options:
      show_root_heading: false
      show_root_toc_entry: false
      show_docstring_description: false
      members: [state_from_dict, is_legal, legal_moves, move_cost, apply_move, is_solved]

---

## Los niveles

Los niveles y cómo se genera cada partida.

::: hanoiarena.levels
    options:
      members: [LEVELS, create_state]

::: hanoiarena.levels.Level
    options:
      show_signature: false

---

## El contrato del jugador

La única clase que implementa un bot.

::: hanoiarena.player.Player

---

## El registro

Cómo se descubren los bots y cómo se buscan por nombre.

::: hanoiarena.registry.Registry

::: hanoiarena.manifest.load_players

---

## La evaluación

Jugar una partida con límites, puntuarla y evaluar a todos los bots.

!!! warning "No es para bots"
    Úsalo para probar tu bot desde otro archivo. Un bot enviado no puede importarlo.

::: hanoiarena.evaluation

---

## El solucionador

La solución exacta. La evaluación la usa para puntuar, y la página web, para dar
pistas.

!!! danger "No es para bots"
    Un bot enviado no puede importar este módulo: encontrar buenos movimientos es el
    ejercicio. Una comprobación automática lo rechaza.

::: hanoiarena.solver
