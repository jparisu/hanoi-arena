# Configuración del repositorio

El [flujo de trabajo](workflow.md) y las [Actions](actions.md) solo *ayudan* si el
equipo de verdad los sigue. Esta página trata de hacer que se **impongan**:
configurar el repositorio para que `main` no pueda romperse por accidente, y para
que cada cambio pase por un pull request revisado y probado.

!!! info "El orden importa"
    Puedes exigir pull requests y revisiones desde el primer día. Las comprobaciones
    de CI solo se pueden exigir cuando ya existen, y se explican en la página
    siguiente, [GitHub Actions](actions.md). Vuelve entonces a
    [Comprobaciones de estado obligatorias](#comprobaciones-de-estado-obligatorias).

---

## Protección de ramas y rulesets

Por defecto, cualquiera con acceso de escritura puede hacer push directamente a
`main`. Un **ruleset** (el reemplazo moderno de las clásicas *branch protection
rules*) lo bloquea. En **Settings → Rules → Rulesets → New branch ruleset**,
apunta a la rama `main` y activa, como mínimo:

- **Restrict deletions** y **Block force pushes** — el historial de `main` no
  puede borrarse ni reescribirse.
- **Require a pull request before merging** — nada de pushes directos a `main`;
  cada cambio llega como un pull request.

Pon también **Enforcement status** en **Active**: un ruleset desactivado no protege
nada.

Con esto, `main` queda a salvo de commits directos accidentales, y el
[flujo de trabajo](workflow.md) se convierte en la *única* vía de entrada.

```mermaid
flowchart LR
    D[Push directo a main] -->|bloqueado| X((✗))
    B[Rama] --> PR[Pull request]
    PR -->|revisión + comprobaciones OK| M[main]
```

!!! note "Protege `main`, no todas las ramas"
    Este repositorio tiene una segunda rama permanente, `scores`, donde un workflow
    guarda los resultados de los bots. El ruleset apunta solo a `main`: si abarcara
    todas las ramas, ese workflow no podría escribir. Véase
    [Por qué una rama aparte](actions.md#por-que-una-rama-aparte).

---

## Revisiones obligatorias

Dentro de la regla "Require a pull request", pon **Require approvals** en al menos
**1**. Ahora un pull request no puede fusionarse hasta que un compañero lo haya
revisado y aprobado — el principio de los cuatro ojos, impuesto. Nadie puede aprobar
su propio pull request, así que hacen falta al menos dos personas.

Vale la pena conocer dos opciones relacionadas:

- **Dismiss stale approvals when new commits are pushed.** Si el autor sube más
  cambios después de una aprobación, la aprobación se anula y quien revisa debe
  mirar de nuevo — así nadie fusiona código que en realidad nunca se revisó.
- **Require review from Code Owners.** Si añades un archivo `CODEOWNERS`, los
  cambios en ciertas rutas deben aprobarlos sus propietarios designados.

---

## Comprobaciones de estado obligatorias

Aquí es donde entran las [Actions](actions.md). Activa **Require status checks to
pass before merging** y añade las comprobaciones que deben estar en verde. GitHub las
llama por el nombre del **job**, no del workflow. En este repositorio son cinco:

| Comprobación | Workflow | Qué garantiza |
| --- | --- | --- |
| `test (3.10)`, `test (3.12)`, `test (3.14)` | Tests | las pruebas pasan en cada versión de Python |
| `custom-players` | Custom players | los bots enviados cumplen las normas y no repiten nombre |
| `build-docs` | Docs | la documentación se construye sin avisos |

**`custom-players` es fácil de olvidar y es la que juzga a los bots.** Sin ella, un bot
que falla, o que repite el nombre de otro, se podría fusionar con la comprobación en
rojo. Los workflows Evaluation y Pages no van en la lista: no se ejecutan en los pull
requests.

!!! tip "¿No aparece en el buscador?"
    GitHub sugiere las comprobaciones que ya se han ejecutado en el repositorio. Abre
    un primer pull request, deja que terminen y vuelve a esta pantalla.

!!! warning "Una comprobación obligatoria debe poder ejecutarse en todos los PR"
    Si marcas como **obligatorio** un workflow filtrado por `paths:`, cualquier
    pull request que no toque esas rutas deja la comprobación en estado
    "Expected" para siempre, y el botón de fusión nunca se desbloquea. Por eso
    [`docs.yml`](actions.md#construir-la-documentacion) no tiene filtro `paths`
    en su disparador `pull_request`.

Un pull request cuyas comprobaciones están en rojo ya no puede fusionarse, sin
importar quién lo apruebe. Las puertas de calidad automatizadas y la revisión
humana se refuerzan mutuamente:

- la máquina detecta lo que se le escapa a los humanos (una prueba que falla, una
  errata, un enlace roto);
- el humano detecta lo que se le escapa a las máquinas (un mal diseño, código poco
  claro, un enfoque equivocado).

!!! tip "Exige también que la rama esté al día"
    La opción **Require branches to be up to date before merging** obliga a que un
    pull request incluya el `main` más reciente antes de poder fusionarse, de modo
    que las comprobaciones se ejecutaron contra lo que realmente va a entrar — no
    contra una base desactualizada. Aquí importa: si dos pull requests abiertos usan
    el mismo nombre de bot, los dos están en verde por separado. Solo el segundo, al
    actualizarse con el primero ya fusionado, puede detectar el duplicado.

---

## Otros ajustes útiles

Unos cuantos ajustes más mantienen el repositorio ordenado, en su mayoría bajo
**Settings → General** y el ruleset:

| Ajuste | Qué consigue |
|---|---|
| **Automatically delete head branches** | la rama se borra al fusionar el PR: sin limpieza manual, sin ramas muertas acumulándose |
| **Require linear history** | prohíbe los commits de fusión en `main` y deja el historial en línea recta (combina bien con *squash*) |
| **Require signed commits** | solo entran commits con firma verificada; véase [Firma de commits](workflow.md#firma-de-commits) |
| **Require conversation resolution** | ningún comentario de revisión se descarta en silencio: hay que marcarlo como resuelto antes de fusionar |

---

## Buenas prácticas

La configuración impone reglas, pero un proyecto saludable también depende de
hábitos que los ajustes no pueden comprobar:

- **Pull requests con commits bien escritos.** Commits pequeños y atómicos con
  mensajes claros (véase
  [Flujo de trabajo § Buenas prácticas de commit](workflow.md#buenas-practicas-de-commit))
  hacen la revisión rápida y el historial legible.
- **Verde antes de la revisión.** Consigue que las comprobaciones pasen antes de
  pedirle a un compañero que revise — no gastes su tiempo en algo que CI habría
  detectado.
- **Contribución equilibrada.** En un trabajo en equipo, todos deberían abrir pull
  requests y todos deberían revisarlos. La página **Insights → Contributors** hace
  visible el equilibrio (o el desequilibrio).
- **Revisa con amabilidad y concreción.** Comenta sobre el código, no sobre la
  persona; sugiere, no te limites a rechazar.

Juntos, las reglas impuestas y estos hábitos son lo que permite a un equipo
moverse rápido *sin* romper `main` ni pisarse el trabajo unos a otros.

!!! danger "Los workflows programados se desactivan tras 60 días de inactividad"
    GitHub apaga los disparadores `schedule:` en un repositorio sin actividad
    durante dos meses, y solo te avisa por correo. Si después de unas vacaciones la
    evaluación semanal ya no se ejecuta, comprueba esto primero y reactívala desde la
    pestaña Actions.

---

**Siguiente:** [GitHub Actions](actions.md) — los workflows que hay detrás de las comprobaciones obligatorias.

**También:** [Pull requests](pull-requests.md)
