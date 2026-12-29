# Guía paso a paso

El proyecto consiste en construir un **juego por turnos de un jugador**: las
reglas como librería de Python, varios niveles de dificultad, una interfaz para
que se conecten bots de otras personas, bots propios, una página donde cualquiera
pueda jugar y una evaluación que puntúe a todos los bots y publique el resultado.
Esta guía ordena ese trabajo en una lista de tareas.

El trabajo se reparte en siete pasos, numerados del 0 al 6, y cada paso en varias
tareas, de la **T0.1** a la **T6.3**. Cada tarea se apoya en la anterior, de modo
que saltarse una obliga a volver a ella más tarde con más código encima.

## Cómo se usa

Cada tarea describe qué debe quedar hecho en cada momento.
Decidir cómo hacerlo forma parte del ejercicio, y la técnica que
hace falta está explicada en la sección de la [Guía](index.md) que cada tarea
enlaza.

Toda tarea termina en un resultado observable —una URL que se abre, un comando
que responde, una prueba que pasa— señalado en un recuadro verde. Mientras ese
resultado no se pueda demostrar, la tarea sigue abierta.

Bajo el título de cada tarea aparece el **requisito** del enunciado al que
contribuye, numerado del 1.1 al 5.3. Son dos numeraciones distintas: **T1.2** es
una tarea de esta guía y **1.2** es un requisito del enunciado. La tabla
[Qué página ayuda con cada requisito](index.md#que-pagina-ayuda-con-cada-requisito)
hace el camino inverso.

!!! note "El enunciado manda"
    Esta guía propone un camino, no el único. Lo que se evalúa son los requisitos
    del enunciado publicado en Canvas; si los dos textos no coinciden, vale el
    enunciado.

!!! warning "Las Torres de Hanói son el ejemplo, no la plantilla"
    Cada tarea señala cómo está resuelta en este repositorio. Sirve para ver una
    solución posible, no para copiar la estructura: el equipo tiene que entender y
    defender la suya. Además, **Hanói no se puede elegir**. Es demasiado sencillo:
    con 3 postes tiene una solución exacta conocida, y dos de sus tres niveles
    empiezan siempre igual, mientras que en vuestro juego cada partida debe ser
    distinta.

---

## El recorrido completo

```mermaid
flowchart LR
    S0["0 · El repositorio"] --> S1["1 · El juego"]
    S1 --> S2["2 · La plataforma"]
    S2 --> S3["3 · Los bots"]
    S3 --> S4["4 · La web"]
    S4 --> S5["5 · La evaluación"]
    S5 --> S6["6 · La entrega"]
```

| Paso | Qué construyes | Cuando acaba, tienes | Requisitos principales |
|---|---|---|---|
| **0** | el repositorio | un proyecto vacío público, instalable, protegido y documentado | 5.1, 5.2, 5.3 |
| **1** | las reglas y los niveles | un juego correcto, jugable desde un prompt de Python | 1.1 |
| **2** | la interfaz `Player` | una plataforma a la que alguien de fuera le puede conectar un bot | 2.1, 2.2, 2.3 |
| **3** | los bots | un bot que juega bien, con resultados medidos, y otro en el juego de otro equipo | 3.1, 3.2, 3.3 |
| **4** | la página web | una URL pública donde cualquiera juega | 1.2, 1.3 |
| **5** | la evaluación | una clasificación que se publica sola | 4.1, 4.2 |
| **6** | la entrega | un proyecto que otra persona puede usar y que el equipo sabe explicar | todos |

---

## Índice

[TOC]

---

## Tres reglas, antes de empezar

Estas tres reglas se aplican desde el Paso 1 hasta el final del proyecto. Son la
forma en la que trabaja cualquier equipo que comparte un repositorio.

**1. Todo entra por pull request. Nadie escribe directamente en `main`.**
Cada cambio vive primero en una rama y llega a `main` a través de un pull request
que otra persona aprueba. `main` es la versión que funciona, la que se despliega y
la que ve quien llega de fuera, así que nunca debería contener trabajo a medias.
La única excepción es el Paso 0, donde todavía no hay nada que proteger.

**2. Nada se fusiona sin revisión, sin tests y sin documentación.**
Un pull request está listo cuando otra persona lo ha leído y aprobado, cuando las
comprobaciones automáticas están en verde y cuando la documentación refleja lo que
el cambio hace. Revisar no es desconfiar del compañero: es la forma más barata de
encontrar errores y la única manera de que todo el equipo conozca todo el código.

**3. Cada paso termina en un estado estable.**
Al cerrar un paso, el proyecto tiene que estar entero: los tests pasan, la
documentación está publicada y lo que funcionaba antes sigue funcionando. Un paso
que deja el repositorio a medias convierte el siguiente en una reparación, y el
problema se arrastra hasta el final.

---

## Paso 0 — El repositorio

El repositorio es el lugar donde vive el proyecto, y queda configurado antes de
que exista una sola línea de juego: público, instalable, protegido, con pruebas
automáticas y con un sitio de documentación publicado.

Es el único paso que se trabaja directamente sobre `main`. A partir del Paso 1,
todo cambio llega por pull request.

---

### 📌 **T0.1 — El repositorio**

**Requisito:** 5.1

El repositorio se crea **público** en GitHub, con un nombre corto y descriptivo,
y con los tres archivos que GitHub ofrece al crearlo: un `README`, un
`.gitignore` para Python y una licencia. Los compañeros de equipo se invitan como
colaboradores desde el primer momento.

La licencia es la parte que más gente se salta y la que más consecuencias tiene.
Un repositorio público sin licencia no es software libre, porque por defecto se
aplica el copyright y nadie puede reutilizar el código legalmente. La licencia
recomendada es **MIT**, salvo que el equipo tenga un motivo concreto para elegir
otra.

**Referencias.** [Primeros pasos](github/first-steps.md) ·
[Elegir una licencia](github/first-steps.md#elegir-una-licencia)

!!! check "Resultado"
    Existe una URL pública del repositorio, y los compañeros de equipo pueden
    clonarlo y subir una rama.

---

### 📌 **T0.2 — El paquete instalable**

**Requisito:** 1.1

El proyecto deja de ser una carpeta de scripts y pasa a ser un paquete de Python
instalable. Eso significa un archivo `pyproject.toml` que lo describe y el código
colocado bajo `src/tujuego/`, instalado después en modo editable dentro de un
entorno virtual.

La estructura `src/` no es una decoración. Impide que Python importe la carpeta de
código por accidente, de forma que las pruebas se ejecutan contra el paquete tal y
como lo recibe quien lo instala, y no contra los archivos sueltos del directorio
de trabajo. A partir de aquí, todo lo que venga después —las pruebas, la
aplicación web, la evaluación y el bot de otra persona— puede importar el juego con
una sola línea.

**Referencias.** [Qué es una librería](python-library/library.md) ·
[Organización](python-library/organization.md#the-src-layout) ·
[Instalación y uso](python-library/installation-and-usage.md)

!!! check "Resultado"
    La instrucción `import tujuego` funciona desde cualquier directorio del
    sistema, no solo desde la carpeta del proyecto.

---

### 📌 **T0.3 — El flujo de trabajo**

**Requisito:** 5.2

La rama `main` se protege en la configuración del repositorio: pasa a exigir un
pull request, al menos una revisión aprobatoria, y deja de admitir escrituras
directas. El repositorio recibe además una plantilla de pull request, para que
todos los cambios respondan a las mismas preguntas: qué hace el cambio, y si se
han actualizado las pruebas y la documentación.

Conviene hacerlo mientras el repositorio está vacío y la regla no molesta a nadie.
Aplicarla a mitad del proyecto obliga a deshacer semanas de costumbres ya
adquiridas, y para entonces la protección se percibe como un estorbo en lugar de
como la forma normal de trabajar.

**Referencias.**
[Configuración del repositorio](github/repository-configuration.md) ·
[Pull requests](github/pull-requests.md#plantillas-de-pull-request)

!!! check "Resultado"
    Un intento de `git push origin main` se rechaza, y un pull request indica
    claramente que necesita una revisión aprobatoria antes de poder fusionarse.

---

### 📌 **T0.4 — Las comprobaciones automáticas**

**Requisito:** 5.3

El repositorio incorpora un flujo de trabajo de GitHub Actions, definido en
`.github/workflows/tests.yml`, que en cada cambio instala el paquete y ejecuta las
pruebas con `pytest` junto a un analizador de estilo. Ese flujo se declara después
como **comprobación de estado obligatoria** en las reglas de la rama `main`.

Todavía no hay nada que merezca la pena probar, así que basta con una prueba que
compruebe que el paquete se importa correctamente. Lo que se construye en esta
tarea es el mecanismo, no la cobertura. Una vez declarado obligatorio, un conjunto
de pruebas en rojo deja de ser un aviso que alguien tiene que recordar mirar y
pasa a ser un botón de fusión bloqueado.

**Referencias.** [GitHub Actions](github/actions.md#ejecutar-las-pruebas) ·
[Comprobaciones obligatorias](github/repository-configuration.md#comprobaciones-de-estado-obligatorias)

!!! check "Resultado"
    Un pull request muestra una comprobación en verde, y una prueba rota a
    propósito la pone en rojo e impide fusionar el cambio.

---

### 📌 **T0.5 — El sitio de documentación**

**Requisito:** 2.3

El proyecto publica un sitio de documentación desde el principio. Hacen falta un
archivo `mkdocs.yml`, un `docs/index.md` con al menos un párrafo dentro, el
repositorio importado en Read the Docs y la insignia de construcción añadida al
`README`.

La documentación se escribe mejor mientras el proyecto avanza, porque cada paso
siguiente tiene ya un sitio donde escribir lo que acaba de decidir. La alternativa
es dejarla para el final, y la documentación escrita de golpe la última semana
describe el proyecto que alguien recuerda, no el que existe.

**Referencias.** [Documentar un proyecto](documentation/documentation.md) ·
[MkDocs](documentation/mkdocs.md) ·
[Read the Docs](documentation/readthedocs.md)

!!! check "Resultado"
    Existe una URL de documentación en vivo, con una página dentro, que se
    reconstruye automáticamente con cada cambio.

!!! success "Fin del Paso 0"
    Un proyecto vacío que ya es profesional: público, instalable, protegido,
    probado en cada cambio y documentado en una URL real. Todavía no funciona
    nada. Todo está listo para que algo funcione.

---

## Paso 1 — El juego

El juego empieza por sus reglas, sin interfaz, sin bots y sin adornos. Al
terminar existe un juego correcto y completo, con varios niveles, jugable desde
un intérprete de Python.

---

### 📌 **T1.1 — Las reglas, antes que el código**

**Requisito:** 1.1

El juego se describe primero en prosa, en una página de `docs/`, para alguien que
no ha oído hablar de él nunca. La descripción cubre la posición inicial, en qué
consiste un turno, qué hace que un movimiento sea legal, cuál es el objetivo,
cuándo termina la partida —también cuando se termina **sin** resolverla— y cómo se
puntúa.

Escribir esta página saca a la luz las ambigüedades del juego —*¿se puede deshacer
un movimiento?, ¿qué ocurre si no queda ninguno legal?, ¿toda posición inicial
tiene solución?*— en el momento en el que todavía no cuestan nada. Si no aparecen
aquí, aparecen a mitad de la aplicación web, con tres archivos ya construidos
sobre la respuesta equivocada.

Si el juego tiene **información oculta** o **azar**, la página lo dice de forma
explícita. Esas dos propiedades condicionan el diseño de todo lo que viene
después, y son decisiones que hay que tomar ahora en lugar de descubrirlas más
tarde.

**Referencias.** [Documentar un proyecto](documentation/documentation.md) ·
[Reglas del juego](../game/rules.md)

!!! check "Resultado"
    Existe una página de reglas con la que una persona ajena al equipo podría
    jugar una partida completa sobre papel.

---

### 📌 **T1.2 — El estado y el movimiento**

**Requisito:** 1.1

El equipo decide qué datos describen por completo un momento de la partida, y cuál
es el dato más pequeño que describe un movimiento. Conviene construirlos con tipos
básicos —enteros, tuplas, cadenas— porque así se pueden imprimir, comparar, copiar
y enviar como JSON a un navegador con muy poco trabajo adicional.

Hay tres decisiones que merecen una discusión explícita:

- **Qué lleva el estado.** Todo lo que un jugador necesita para decidir: la
  posición, el objetivo, lo que lleva gastado y lo que le queda. Así un bot recibe
  un único objeto y nada más.
- **Qué no lleva.** Lo que el jugador no debe saber: las casillas sin descubrir, la
  solución, la semilla o los próximos sucesos aleatorios. Si el juego tiene algo de
  eso, hacen falta dos cosas distintas, el estado completo y la **vista** que
  recibe el jugador.
- **Si es inmutable.** Aquí la respuesta recomendada es que sí: aplicar un
  movimiento devuelve un estado nuevo en lugar de modificar el que ha recibido. Un
  bot que modifica sin querer el tablero que le han pasado produce un error difícil
  de localizar.

En Hanói no hay nada oculto, así que el estado completo es también lo que ve el
bot. Es una clase inmutable, y un movimiento es una pareja `(from_peg, to_peg)`:

```python
@dataclass(frozen=True)
class State:
    pegs: Pegs                    # los discos de cada poste, de abajo arriba
    target: int                   # el poste donde debe acabar la torre
    cost: int = 0                 # coste pagado hasta ahora
    moves: int = 0                # movimientos hechos hasta ahora
```

**Referencias.** [Organización](python-library/organization.md) ·
[`game.py`](https://github.com/jparisu/hanoi-arena/blob/main/src/hanoiarena/game.py)

!!! check "Resultado"
    Una posición inicial se puede escribir en un intérprete de Python e imprimirse
    por pantalla.

---

### 📌 **T1.3 — Las reglas como funciones puras**

**Requisito:** 1.1

Las reglas se implementan como un conjunto reducido de funciones. Casi cualquier
juego por turnos de un jugador se sostiene con cuatro, y estas son las de Hanói:

| Función | Responde |
|---|---|
| `legal_moves(state)` | qué movimientos hay |
| `is_legal(state, move)` | si este movimiento se puede hacer |
| `apply_move(state, move)` | qué estado queda después |
| `is_solved(state)` | si se ha alcanzado el objetivo |

Si en tu juego también se puede perder, añade una quinta, `is_over(state)`: dice si la
partida ha terminado, con el objetivo alcanzado o no.

Estas funciones deben ser **puras**: no imprimen, no leen de la entrada estándar,
no tocan archivos y no dependen de ningún estado global. Si el juego tiene azar,
el generador aleatorio llega como argumento. Todo lo demás del proyecto —el bucle
de terminal, los bots, la aplicación web y la evaluación— llama a estas funciones,
y solo pueden estar de acuerdo entre sí si existe un único lugar donde viven las
reglas.

La frontera debe ser estricta: `apply_move` lanza una excepción cuando recibe un
movimiento ilegal, en lugar de hacer en silencio algo razonable. Así, el error de
un bot falla de inmediato y en el sitio donde se ha producido, en vez de corromper
la partida y manifestarse tres movimientos después.

**Referencias.** [API](python-library/api.md) ·
[Estructura del código](../game/advanced/code-structure.md)

!!! check "Resultado"
    En un intérprete de Python, aplicar un movimiento a una posición devuelve la
    posición siguiente, y la posición original permanece intacta.

---

### 📌 **T1.4 — Los niveles y las partidas**

**Requisito:** 1.1

El juego ofrece **al menos tres niveles** de dificultad, que se distinguen por algo
más que el nombre: el tamaño, las reglas activas, la información visible o los
sucesos aleatorios. Un nivel es un conjunto de parámetros, no una copia del código.

Cada partida debe ser distinta de la anterior, así que hace falta un generador: a
partir de un nivel y una **semilla** produce una posición inicial. Con la misma
semilla sale siempre la misma partida, y eso es lo que permite repetir un error,
escribir una prueba y poner a todos los bots delante de las mismas partidas.

El generador tiene además una obligación fácil de olvidar: no debe producir
partidas **imposibles** ni partidas ya resueltas. Muchos rompecabezas tienen
posiciones iniciales sin solución. La forma más sencilla de evitarlas suele ser
partir de la solución y deshacer movimientos legales.

En Hanói, los niveles son estos, y `create_state(level, seed)` crea la partida:

```python
LEVELS: tuple[Level, ...] = (
    Level("easy", pegs=3, discs=4),
    Level("medium", pegs=4, discs=6),
    Level("hard", pegs=4, discs=7, start=START_RANDOM),
)
```

**Referencias.**
[`levels.py`](https://github.com/jparisu/hanoi-arena/blob/main/src/hanoiarena/levels.py)

!!! check "Resultado"
    Dos semillas distintas del mismo nivel dan dos partidas distintas, la misma
    semilla da dos veces la misma, y todas se pueden resolver.

---

### 📌 **T1.5 — La puntuación y el tiempo**

**Requisito:** 1.1

Cada partida se evalúa con **dos criterios**: la puntuación y el tiempo. Se guardan
por separado, porque mezclarlos en un solo número esconde lo que ha pasado: no es
lo mismo un bot lento que juega bien que uno rápido que juega mal.

La **puntuación** debe permitir comparar partidas de tamaños distintos, así que
necesita una referencia: la solución óptima si se puede calcular, la mejor
conocida si no, o un valor fijo por nivel. También hay que decidir cuánto vale una
partida sin resolver. En Hanói la puntuación es `100 * óptimo / coste`, y 0 si no
se resuelve.

El **límite de tiempo** se aplica a cada jugada, **incluidos el inicio de la partida
y la primera jugada**. Es un parámetro y no una constante escondida en el código:
una persona necesita un minuto donde un bot necesita un segundo, y a veces conviene
quitarlo. Pertenece a quien dirige la partida, no a las reglas, que siguen siendo
funciones puras.

En un juego de un jugador hace falta algo más. No hay un rival que termine la
partida, y un bot que da vueltas en círculo cumple siempre el límite por jugada. Un
máximo de movimientos, o un tiempo total por partida, garantiza que toda partida
acaba. Hanói usa los dos:

```python
@dataclass(frozen=True)
class Limits:
    move_ms: float | None = DEFAULT_MOVE_MS    # cada jugada, también la primera
    build_ms: float | None = DEFAULT_BUILD_MS  # el inicio: construir el jugador
    total_ms: float | None = DEFAULT_TOTAL_MS  # la partida entera
```

**Referencias.** [La evaluación](../game/advanced/evaluation.md)

!!! check "Resultado"
    La página de reglas explica cómo se calcula la puntuación, con un ejemplo, y
    cuánto tiempo hay por jugada. El límite se cambia sin tocar las reglas.

---

### 📌 **T1.6 — Las pruebas de las reglas**

**Requisitos:** 1.1 y 5.3

Las reglas se prueban en un archivo `tests/test_game.py` que refleja el nombre de
`src/tujuego/game.py`. Un módulo de código corresponde a un módulo de pruebas, y
esa correspondencia hace evidente de un vistazo cuándo falta una prueba.

Lo primero que se comprueba son las propiedades que son ciertas en cualquier
juego: los movimientos legales de una posición calculada a mano, que `apply_move`
no modifica su entrada, que un movimiento ilegal lanza una excepción, que una
posición resuelta se detecta como tal, y que una secuencia de movimientos
predefinida termina con la puntuación esperada.

Después se cubren los casos incómodos, que es donde se concentran los errores: el
tablero más pequeño posible, la posición con un único movimiento legal o con
ninguno, el movimiento en el borde del tablero, la partida que agota sus
movimientos y todo lo que no es un movimiento, como `None` o una tupla con tres
elementos.

**Referencias.** [Pruebas](python-library/testing.md)

!!! check "Resultado"
    La orden `pytest` termina en verde en local, y la comprobación automática
    aparece en verde en el pull request.

---

### 📌 **T1.7 — Una partida completa desde Python**

**Requisito:** 1.1

Un bucle breve permite jugar una partida entera desde el terminal: pregunta el
nivel, imprime el estado, lee un movimiento por teclado, lo aplica y repite hasta
que la partida termina, momento en el que muestra la puntuación y el tiempo. Una
persona, un teclado y ninguna interfaz gráfica.

El bucle pone a prueba todo lo anterior. Si resulta incómodo de
escribir —porque obliga a acceder a las interioridades de las estructuras, o a
mantener por fuera una variable que debería formar parte del estado, o a tratar el
primer turno como un caso especial— entonces la API está mal diseñada, y
corregirla ahora es mucho más sencillo que hacerlo con una aplicación web
construida encima.

El bucle vive fuera de la librería, como un script o como un pequeño punto de
entrada de consola. El paquete debe seguir siendo importable y silencioso.

**Referencias.**
[Instalación y uso](python-library/installation-and-usage.md)

!!! check "Resultado"
    Una persona del equipo juega en un terminal una partida completa de cada nivel,
    de principio a fin.

!!! success "Fin del Paso 1"
    Tu juego existe y es correcto, sin ninguna interfaz. Quien instale tu
    paquete puede jugar desde un prompt de Python.

---

## Paso 2 — La plataforma

La plataforma es el punto donde se conecta un bot, incluido uno escrito por
alguien que no ha visto nunca el código del proyecto.

---

### 📌 **T2.1 — La interfaz `Player`**

**Requisito:** 2.1

La plataforma define una clase base abstracta con un único método de juego
obligatorio, `choose_move(self, state) -> Move`. La clase añade además una
identidad a nivel de clase —un nombre, los autores y una descripción de una línea—
y una fábrica `create(cls, seed)`, de modo que un bot que utilice azar se pueda
construir de forma reproducible.

El contrato debe ser tan pequeño como el trabajo permita. Cada método que la
interfaz exige es un método que alguien de fuera tiene que implementar
correctamente, y por tanto una forma más de que su bot llegue roto. Un único
método suele ser suficiente.

Conviene decir también **cuánto vive un jugador**. En Hanói, la misma instancia
juega la partida entera, así que un bot puede calcular un plan en la primera jugada
y limitarse a seguirlo después.

Aquí se aplica la decisión de la tarea T1.2 sobre **qué le está permitido ver a un
jugador**. Si no hay información oculta, recibe el estado completo. Si la hay,
recibe una *vista*, nunca la posición completa. Es la única decisión del proyecto
que no se puede añadir más tarde sin rehacer lo que haya encima.

**Referencias.**
[Diseñar una API que otros implementan](python-library/api.md#disenar-una-api-que-otros-implementan) ·
[API de jugador](../game/upload-a-bot/player-api.md)

!!! check "Resultado"
    Existe una clase abstracta que se niega a instanciarse cuando una subclase no
    implementa `choose_move`.

---

### 📌 **T2.2 — El jugador de referencia**

**Requisito:** 2.1

La primera implementación de la interfaz es un jugador aleatorio: consulta los
movimientos legales, elige uno al azar con su propio generador con semilla y lo
devuelve.

Este jugador cumple dos funciones. Demuestra que la interfaz es implementable, y
si escribir el bot más simple posible resulta incómodo, la interfaz se corrige
ahora, cuando todavía existe una sola implementación. Y sirve de vara de medir:
todos los bots del resto del proyecto se comparan contra el aleatorio, y superarlo
es el primer logro significativo de cualquier IA.

Conviene escribirlo como lo escribiría alguien de fuera del equipo, importando
únicamente la API pública. Si el jugador necesita una función auxiliar privada,
esa función forma parte de la API y debería ser pública.

**Referencias.**
[`players/builtin/random.py`](https://github.com/jparisu/hanoi-arena/blob/main/players/builtin/random.py)

!!! check "Resultado"
    El jugador aleatorio juega una partida hasta que termina, resuelta o no, sin
    cometer ningún movimiento ilegal.

---

### 📌 **T2.3 — El ejecutor de partidas**

**Requisito:** 2.1

Una función, `play_game(player, state)`, se encarga de dirigir una partida
completa: construye el jugador, le pide un movimiento, lo comprueba, lo aplica y
repite el ciclo hasta que la partida termina. Al acabar devuelve cómo ha terminado,
el coste o los puntos, el tiempo de cada jugada y el historial de movimientos.

El ejecutor valida **todos** los movimientos antes de aplicarlos, porque es la
frontera entre el código del equipo y el de un desconocido. Y se asegura de que un
bot que modifique lo que recibe solo se perjudique a sí mismo, con un estado
inmutable o con una copia.

También es quien mide el tiempo y aplica los límites de la tarea T1.5. Construir el
jugador cuenta: si no, un bot puede hacer todo su cálculo en el constructor sin que
nadie lo mida.

El ejecutor no sabe *quién* está jugando. Conoce un objeto que tiene un método
`choose_move`, y no sabe nada sobre estrategias ni clasificaciones. Esa ignorancia
es lo que permite reutilizarlo sin modificarlo en el Paso 5.

**Referencias.** [La evaluación](../game/advanced/evaluation.md)

!!! check "Resultado"
    Un bot juega una partida hasta el final, y la función devuelve el resultado, la
    puntuación, el tiempo y la lista de movimientos.

---

### 📌 **T2.4 — El registro y los nombres únicos**

**Requisitos:** 2.1 y 2.2

Los bots se admiten en un único lugar visible: una lista que dice qué archivo y qué
clase entran. La evaluación, la página web y las pruebas recorren esa lista, y
ninguna tiene escrito el nombre de un bot en su código. Añadir un bot es añadir un
archivo y una línea.

El **nombre de cada bot es único**. Es lo que lo identifica en la clasificación, y
dos bots con el mismo nombre mezclan sus resultados o, peor, uno sustituye al otro
sin que nadie se entere. La comprobación automática tiene que **fallar** cuando un
nombre se repite, tanto entre los bots enviados como con los que trae el proyecto.
Un aviso en un registro que nadie lee no basta.

**Referencias.**
[Descubrimiento: una lista explícita](python-library/api.md#descubrimiento-una-lista-explicita-gana-a-un-escaneo-de-carpeta) ·
[`registry.py`](https://github.com/jparisu/hanoi-arena/blob/main/src/hanoiarena/registry.py)

!!! check "Resultado"
    Un pull request con un bot llamado como otro ya admitido se pone en rojo, y el
    mensaje de error dice qué nombre está repetido.

---

### 📌 **T2.5 — La prueba de contrato**

**Requisito:** 2.2

Una prueba recorre **todos** los bots enviados y los hace jugar en todos los
niveles, con varias semillas. Comprueba que se construyen, que declaran quiénes
son, que todos sus movimientos son legales y que responden a tiempo. La prueba se
genera a partir del registro, de forma que admitir un bot nuevo no exija escribir
ninguna prueba nueva.

No resolver una partida **no** es un fallo de contrato: un bot malo es válido y
obtendrá una mala puntuación. Fallar, colgarse o hacer trampas sí lo es.

Que la prueba funciona se demuestra escribiendo bots rotos a propósito: uno que
lanza una excepción, uno que devuelve un movimiento ilegal, uno que no devuelve
nada y uno que no termina nunca. Cada uno de ellos debería fallar de forma limpia y
sin arrastrar a los demás.

Esta prueba es lo que hace seguro aceptar contribuciones de fuera. Sin ella, cada
bot recibido es una revisión de código que hay que hacer perfecta a ojo; con ella,
un pull request defectuoso se pone en rojo por sí solo. En este repositorio tiene
su propio flujo de trabajo, separado del resto de las pruebas, y es una
[comprobación obligatoria](github/repository-configuration.md#comprobaciones-de-estado-obligatorias).

**Referencias.**
[Probar un contrato que implementan otros](python-library/testing.md#probar-un-contrato-que-implementan-otros) ·
[`test_custom_players.py`](https://github.com/jparisu/hanoi-arena/blob/main/tests/test_custom_players.py)

!!! check "Resultado"
    Un bot roto a propósito falla en la integración continua, y un bot correcto
    pasa las comprobaciones sin que nadie tenga que escribirle una prueba propia.

---

### 📌 **T2.6 — La API documentada y el camino de envío**

**Requisito:** 2.3

La plataforma necesita dos documentos, y son documentos de naturaleza distinta. La
**referencia** se genera automáticamente a partir de los docstrings con
`mkdocstrings`, de modo que un parámetro renombrado no pueda dejar atrás una
página obsoleta.

El **tutorial** se escribe a mano y acompaña a una persona desde cero hasta un bot
fusionado: qué archivo copiar, qué método implementar, dónde registrarlo, qué
comando ejecutar para comprobarlo y cómo abrir el pull request. Los pasos van
numerados y el archivo de ejemplo se muestra entero, no como un fragmento suelto.

**Referencias.**
[Documentar un proyecto](documentation/documentation.md) ·
[Páginas de API desde los docstrings](documentation/mkdocs.md#paginas-de-api-desde-los-docstrings) ·
[Enviar un jugador](../game/upload-a-bot/submit-a-player.md)

!!! check "Resultado"
    Una persona ajena al equipo sigue el tutorial y abre un pull request que
    funciona, sin necesidad de hacer ninguna pregunta.

!!! success "Fin del Paso 2"
    Tu juego es una plataforma. Alguien de fuera puede añadirle un bot sin
    abrir tu código, y tus tests le dirán si está roto.

---

## Paso 3 — Los bots

El jugador aleatorio existe desde el paso anterior. Ahora hacen falta bots que
jueguen bien, y resultados medidos que lo demuestren.

---

### 📌 **T3.1 — Superar al jugador aleatorio**

**Requisito:** 3.1

El primer bot aplica una regla práctica sobre el juego de forma voraz: puntúa cada
movimiento legal según lo cerca que parece dejar la partida del objetivo, juega el
que más puntúa y no mira más allá.

Un bot así tropieza enseguida con dos problemas propios de los juegos de un
jugador. Da **vueltas en círculo**, porque el movimiento que mejor puntúa es a
menudo deshacer el anterior, así que necesita recordar por dónde ha pasado. Y cae
en **callejones sin salida**, porque muchos juegos exigen alejarse del objetivo
para poder alcanzarlo.

En Hanói, el bot `greedy` saca 70 puntos en el nivel fácil y menos de 1 en los otros
dos. Aun así conviene construirlo antes que cualquier cosa sofisticada, porque
proporciona una segunda vara de medir y porque su función de puntuación suele ser
el punto de partida de la heurística de la tarea siguiente.

**Referencias.**
[`players/builtin/greedy.py`](https://github.com/jparisu/hanoi-arena/blob/main/players/builtin/greedy.py)

!!! check "Resultado"
    En las mismas partidas del nivel fácil, el bot voraz obtiene una puntuación
    media claramente mayor que el aleatorio.

---

### 📌 **T3.2 — Mirar hacia delante**

**Requisito:** 3.1

El segundo bot planifica. El algoritmo depende del juego:

| El juego es… | Punto de partida |
|---|---|
| determinista, con todo a la vista | **A\*** o **IDA\***, con una heurística |
| igual, pero demasiado grande | búsqueda en haz o A\* ponderado, que renuncian al óptimo |
| de rellenar respetando restricciones | *backtracking* con propagación de restricciones |
| con azar o información oculta | **expectimax** o **búsqueda en árbol de Monte Carlo** |

La pieza que marca la diferencia es la **heurística**, la estimación de lo que falta
para terminar. Si nunca se pasa de la cifra real, A\* encuentra la mejor solución;
si a veces se pasa, puede encontrar otra peor, pero mucho antes. Elegir entre las
dos cosas y saber explicarlo es una parte importante del ejercicio.

El límite de tiempo no es opcional. Una búsqueda sin límite tarda minutos en una
posición grande, y el ejecutor la dará por perdida. El bot vigila su propio reloj y
devuelve lo mejor que tenga antes de que se agote, o planifica una vez y sigue el
plan en las jugadas siguientes.

!!! tip "Recuerda posiciones, no estados"
    Una búsqueda guarda las posiciones que ya ha visitado. Si el estado lleva
    contadores, como el coste o los movimientos hechos, dos estados con el mismo
    tablero no son iguales, y la búsqueda no reconoce que ya ha estado ahí. En
    Hanói hay que recordar `state.pegs`, no `state`.

!!! check "Resultado"
    El bot de búsqueda supera al voraz en todos los niveles, y responde dentro del
    límite de tiempo en la posición más difícil que el equipo consiga encontrar.

---

### 📌 **T3.3 — Medir los bots**

**Requisitos:** 3.1 y 4.1

Un comando hace jugar a cada bot una tanda de partidas e imprime una tabla con su
puntuación media, cuántas ha resuelto y su tiempo por jugada. Todos los bots juegan
**exactamente las mismas partidas**, con las mismas semillas: si cada uno recibe las
suyas, la diferencia puede deberse a la suerte.

Los resultados se miran también **por nivel**. Una media esconde que un bot es
perfecto en los casos pequeños y no termina los grandes.

«Parece mejor» no es un resultado; «obtiene 57 de 100 en 56 partidas, 100 con 3
postes y menos de 50 con 4» sí lo es, y es la frase que permite saber si el último
cambio ha servido de algo. Es, de hecho, la del bot `recursive` de este
repositorio:

```console
$ hanoi-evaluate --out results/leaderboard.json
Ranking (written to results/leaderboard.json):
  1. recursive            score  56.605   solved 56/56   failures 0   0.015 ms/move
  2. greedy               score  23.757   solved 56/56   failures 0   0.052 ms/move
  3. random               score   1.378   solved 56/56   failures 0   0.011 ms/move
```

!!! check "Resultado"
    Existe una tabla con la puntuación y el tiempo del jugador aleatorio, el voraz
    y el de búsqueda, generada por un comando que se puede volver a ejecutar.

---

### 📌 **T3.4 — Explicar cómo decide**

**Requisito:** 3.1

El bot recibe su propia página de documentación: qué heurística usa, qué algoritmo,
cuánto busca y en qué situaciones juega mal. Ser honesto sobre las debilidades
resulta más útil que el elogio, porque una frase como «con 4 postes no aprovecha el
poste libre» le da a quien lee algo concreto que mejorar.

Escribirla prepara además la defensa. Un bot cuya estrategia el equipo no sabe
explicar no cuenta, por buenos que sean sus resultados.

**Referencias.** [Documentar un proyecto](documentation/documentation.md)

!!! check "Resultado"
    Existe una página desde la que una persona ajena al equipo podría reimplementar
    el bot.

---

### 📌 **T3.5 — Un bot para el juego de otro equipo**

**Requisito:** 3.2

El equipo elige el juego de otro equipo, sigue su tutorial y le envía un bot por
pull request. El bot lo escribe entero el equipo: no se reutilizan bots ni
funciones de otros, ni se cambia un parámetro a uno que ya existe. El enunciado
explica qué se considera un bot duplicado y cuántos se pueden enviar.

El pull request sigue las normas del repositorio que lo recibe: su plantilla, su
estilo y sus comprobaciones. Antes de abrirlo se ejecutan en local las mismas
pruebas que ejecutará su integración continua.

Lo que falte en su documentación se lo contáis con un *issue*. Es la misma
información que os conviene recibir a vosotros.

**Referencias.** [Pull requests](github/pull-requests.md) ·
[Enviar un jugador](../game/upload-a-bot/submit-a-player.md)

!!! check "Resultado"
    Existe un pull request en el repositorio de otro equipo, con las
    comprobaciones en verde, y su enlace está anotado para la entrega.

---

### 📌 **T3.6 — Recibir el bot de otro equipo**

**Requisito:** 3.3

El enlace al proyecto se publica en el foro habilitado en Canvas, para que otros
equipos puedan encontrarlo. Cuando llega un pull request, alguien del equipo lo
**lee entero** antes de fusionarlo: es código de otra persona que se va a ejecutar
en vuestra integración continua y en el navegador de quien visite la página.

La revisión comprueba lo que las pruebas no pueden: que el bot no lee archivos ni
usa la red, que no copia a otro y que el cambio solo toca lo que debe tocar. Si hay
algo que corregir, se pide en el propio pull request.

**Referencias.**
[Pull requests](github/pull-requests.md) ·
[Configuración del repositorio](github/repository-configuration.md)

!!! check "Resultado"
    Hay un bot externo fusionado, con una revisión aprobada, y aparece en la
    clasificación.

!!! success "Fin del Paso 3"
    Tu bot supera al aleatorio y al voraz en todos los niveles, y sabes explicar
    por qué. Otro equipo tiene un bot tuyo, y tú tienes uno suyo.

---

## Paso 4 — Construir y desplegar

El juego llega a un sitio donde cualquier persona pueda jugarlo. La forma elegida
es una **página estática**, servida por [GitHub Pages](github/pages.md) desde el
propio repositorio, igual que
[la página de este proyecto](https://jparisu.github.io/hanoi-arena). No hace falta
servidor ni hay coste de alojamiento, y el Python que ya está escrito se ejecuta
directamente en el navegador gracias a
[Pyodide](web-app/static-web/pyodide.md).

!!! note "Streamlit también es una respuesta válida"
    Si el equipo prefiere no escribir nada de JavaScript,
    [Streamlit](web-app/streamlit/index.md) es una ruta igual de legítima. El
    resto del paso sigue aplicándose y solo cambia la mecánica de las tareas T4.1 a
    T4.3. Hay que tener en cuenta dos diferencias: el despliegue ocurre en
    [Streamlit Community Cloud](web-app/streamlit/cloud.md) y no en Pages, así que
    **la URL es distinta y vive en otro servicio**, y una aplicación gratuita
    [se duerme cuando nadie la usa](web-app/streamlit/cloud.md#los-limites-que-te-van-a-morder).

    En cualquiera de los dos casos, **la URL publicada va en el `README.md`**,
    arriba del todo y como enlace. Quien visite el repositorio tiene que poder
    encontrar la página jugable sin preguntar dónde está.

---

### 📌 **T4.1 — Una página servida desde el repositorio**

**Requisito:** 1.3

El repositorio incorpora una carpeta `web/` con tres archivos —`index.html`,
`style.css` y `app.js`— que de momento no muestran más que el nombre del juego. La
opción **Settings → Pages → Source** se configura como **GitHub Actions**, y el
proyecto recibe un flujo de trabajo de despliegue que construye `web/` y lo
publica.

Esto se hace **antes** de que exista nada que enseñar. Poner en marcha el
despliegue mientras la página solo dice «hola» permite equivocarse con calma y
resolver los problemas de permisos sin presión; hacerlo la noche antes de una
demostración, con el juego a medio terminar, sale mucho más caro.

La página se prueba en local sirviendo la carpeta con un servidor, nunca abriendo
el archivo con doble clic. Bajo el protocolo `file://` el navegador bloquea
`fetch()`, y una página que funciona en local pero falla una vez publicada casi
siempre se explica por esto.

**Referencias.**
[Publicar un sitio propio](github/pages.md#publicar-un-sitio-propio) ·
[HTML, CSS y JavaScript](web-app/static-web/html-js.md)

!!! check "Resultado"
    Existe una URL pública en `github.io` que muestra la página provisional y se
    vuelve a desplegar con cada cambio en `main`. El enlace está en el `README`.

---

### 📌 **T4.2 — El juego dentro del navegador**

**Requisito:** 1.2

Un script de construcción comprime `src/tujuego/` en un archivo `web/py.zip`, y la
página carga Pyodide, descarga ese archivo, lo descomprime e importa el paquete.
Entre el Python y la página se sitúa **un módulo puente** que expone exactamente
las funciones que la página necesita, y que intercambia cadenas JSON a través de
la frontera entre Python y JavaScript.

La alternativa, reimplementar las reglas en JavaScript, produce dos versiones de
aquello que costó todo el Paso 1 dejar bien, y esas dos versiones acaban no
coincidiendo. Debe haber un único motor, utilizado por igual desde las pruebas, la
evaluación y la página.

El archivo `py.zip` es una salida generada: lo produce el flujo de despliegue y se
queda fuera del control de versiones, porque incluirlo en Git convierte cada
reconstrucción en un cambio que revisar.

**Referencias.** [Python en el navegador](web-app/static-web/pyodide.md) ·
[La página web](../game/advanced/web.md)

!!! check "Resultado"
    Desde la consola del navegador se le pueden pedir al puente los movimientos
    legales de una posición, y la respuesta procede del Python del proyecto.

---

### 📌 **T4.3 — El tablero y el clic**

**Requisito:** 1.2

La página dibuja el tablero a partir del estado, con un elemento por casilla,
poste o celda. Al pulsar esos elementos se produce un movimiento, que se
aplica a través del puente y provoca que la página se vuelva a dibujar a partir
del estado nuevo. El redibujado parte siempre del estado: modificar directamente
lo que se ve y confiar en que siga coincidiendo con la partida no funciona.

Todo el dibujado vive en una única función, que se invoca desde todos los lugares
donde aparezca el tablero. Dos copias de un renderizador de tablero empiezan a
divergir en cuestión de días.

**Referencias.** [HTML, CSS y JavaScript](web-app/static-web/html-js.md)

!!! check "Resultado"
    Una persona puede llevar una partida desde el principio hasta la solución
    usando solo el navegador.

---

### 📌 **T4.4 — Una partida completa**

**Requisito:** 1.2

La página incorpora lo que convierte un tablero en un juego: un selector con los
**tres niveles** o más, el coste o los puntos a la vista, un **límite de tiempo por
jugada** que se puede cambiar o quitar, y un final que muestra la puntuación y el
tiempo. Al agotarse el tiempo tiene que ocurrir algo definido en las reglas, no
solo ponerse un número en rojo.

Todo lo que esta tarea necesita ya existe: los niveles, la puntuación y los límites
del Paso 1, y un puente capaz de llamarlos. Si la tarea exige escribir lógica de
juego nueva, es señal de que algo se ha filtrado a la capa equivocada; la página
hace preguntas sobre el juego, pero no las responde.

De forma opcional, la página puede dejar que un bot juegue la partida mientras la
persona mira, eligiéndolo de la lista de jugadores registrados. Es la mejor forma
de entender qué hace bien y qué hace mal. Si el juego tiene información oculta, la
página enseña solo lo que puede ver el jugador, también cuando juega un bot.

!!! check "Resultado"
    Una persona abre la URL, elige un nivel y juega una partida completa, incluido
    el final con su puntuación y su tiempo.

---

### 📌 **T4.5 — Sobrevivir a quien la usa**

**Requisitos:** 1.2 y 1.3

La página se somete a prueba intentando romperla: hacer un movimiento ilegal,
pulsar un elemento que ya no está, hacer doble clic, dejar que se agote el tiempo,
pulsar con la partida ya terminada, recargar a mitad de partida y abrirla en un
móvil. Cada una de esas acciones debería producir un mensaje claro o no producir
nada, pero nunca una página en blanco ni un botón que deja de responder.

Una página estática no tiene registro de servidor, así que una excepción que se
escapa resulta invisible para el equipo: quien la usa ve un botón que no hace nada
y no tiene forma de contar lo que ha pasado. Por eso la página captura los errores
de forma global, los muestra en algún sitio visible, y conecta cada una de sus
partes de manera independiente, para que un fallo en una no desarme el resto en
silencio.

**Referencias.**
[Fallar en voz alta](web-app/static-web/html-js.md#fallar-en-voz-alta)

!!! check "Resultado"
    La página no se rompe por mucho que se pulse, y una persona con un móvil y el
    enlace juega una partida completa sin que nadie la ayude.

!!! success "Fin del Paso 4"
    Un enlace que puedes mandarle a cualquiera. No instalan nada, y juegan a tu
    juego.

---

## Paso 5 — La evaluación

La evaluación decide qué bot es mejor. Se ejecuta de forma automática y publica su
resultado donde cualquiera puede consultarlo.

---

### 📌 **T5.1 — Las mismas partidas para todos**

**Requisito:** 4.1

Cada bot registrado juega la misma lista de partidas: varios niveles, y varias
semillas en cada uno. Las partidas se juegan reutilizando `play_game` de la tarea
T2.3 sin modificarlo; si aparece la necesidad de escribir un segundo ejecutor, es
que el primero sabía demasiado sobre quién jugaba.

De cada bot se publican los **dos criterios**: la puntuación media y el tiempo por
jugada. El orden de la clasificación necesita una regla escrita. En Hanói decide
solo la puntuación, y dos bots con la misma comparten puesto; el tiempo se muestra
al lado. Usar el tiempo como desempate también es razonable, pero el mismo bot
tarda distinto en cada máquina y en cada ejecución.

Los niveles que sirven para clasificar bots pueden ser más que los que se ofrecen a
las personas. Si todos los bots resuelven todo, o ninguno resuelve nada, la
clasificación no distingue entre ellos.

Toda la ejecución se siembra a partir de un único número, que se guarda con los
resultados, para que cualquiera pueda repetirla y obtener las mismas puntuaciones.
Una clasificación que nadie puede reproducir es una clasificación en la que nadie
confía. Usar otra semilla en cada ejecución, como hace este repositorio, evita que
un bot se ajuste a unas partidas concretas.

**Referencias.** [La evaluación](../game/advanced/evaluation.md)

!!! check "Resultado"
    Un comando evalúa a todos los bots e imprime la clasificación completa en el
    terminal, y dos ejecuciones con la misma semilla dan las mismas puntuaciones.

---

### 📌 **T5.2 — Sobrevivir a un jugador malo**

**Requisito:** 4.1

Una evaluación se ejecuta sin supervisión y con código escrito por otras personas
dentro. El fallo que importa no es que un bot juegue mal, sino que un bot se lleve
por delante toda la ejecución. Lanzar una excepción, devolver un movimiento ilegal,
no devolver nada, no devolver nunca o tardar demasiado en construirse: cada una de
esas conductas debe costarle al infractor la partida en la que ocurre, y nada más.

Casi todo se resuelve capturando excepciones y validando el movimiento. El caso
difícil es el bot que **no termina nunca**: Python no puede detener una función
atascada desde fuera, así que hay que ejecutarla en otro proceso y matarlo cuando se
agota el tiempo.

Este comportamiento se demuestra con pruebas y con bots rotos a propósito: uno que
falla, uno que hace trampas, uno que da vueltas en círculo y otro que se queda
bloqueado. Cada uno debe perder únicamente sus propias partidas mientras la
ejecución llega hasta el final.

**Referencias.** [Pruebas](python-library/testing.md) ·
[La evaluación](../game/advanced/evaluation.md)

!!! check "Resultado"
    Un bot que lanza una excepción en cada movimiento queda último con un motivo
    registrado, y la evaluación sigue produciendo la tabla completa.

---

### 📌 **T5.3 — La clasificación en un archivo**

**Requisito:** 4.1

La clasificación se emite como JSON en un archivo, y no solo por la salida
estándar. El archivo incluye la hora en la que terminó la ejecución, los límites
aplicados, la clasificación ordenada y los metadatos de cada jugador que una página
necesita para dibujar la tabla sin saber nada más.

El archivo es lo que hace posibles las dos tareas siguientes: lo guarda la
integración continua, lo lee la aplicación web y cualquiera puede comprobar de
dónde sale un número. Nada de eso es posible si el resultado solo existió en un
terminal que ya se ha cerrado.

En la rama `main` **no** se guarda. Es una salida generada, como `py.zip`, y va en
`.gitignore`; la tarea siguiente le da su propio sitio.

**Referencias.** [El marcador](../game/advanced/scoreboard.md)

!!! check "Resultado"
    Existe un archivo `leaderboard.json` que se puede abrir y leer, y un comando
    que lo regenera desde cero.

---

### 📌 **T5.4 — Ejecución automática**

**Requisito:** 4.2

Un flujo de trabajo ejecuta la evaluación cada vez que se fusiona un pull request en
`main`, además de una vez por semana, y admite también el lanzamiento manual
mediante `workflow_dispatch`.

El resultado necesita un sitio donde guardarse, y no puede ser `main`: está
protegida, y un flujo de trabajo no debería saltarse la regla que cumple todo el
equipo. La solución de este repositorio es una **rama aparte, `scores`**, que solo
contiene la clasificación. El flujo escribe ahí, nadie tiene que aprobar nada y el
historial de `main` se queda con los cambios de verdad.

Hay dos trampas que conviene conocer de antemano:

- **Un commit creado por un flujo de trabajo con su token por defecto no emite
  ningún evento `push`.** El despliegue de Pages no se entera de que existe una
  clasificación nueva, así que debe escuchar además a la finalización del flujo de
  la evaluación, mediante `workflow_run`.
- **Los bots son código de otras personas.** El trabajo que los ejecuta no debe
  tener permiso de escritura en el repositorio. Un trabajo juega las partidas y
  otro, que no ejecuta ningún bot, guarda el resultado.

**Referencias.** [GitHub Actions](github/actions.md) ·
[Cuando el sitio no se vuelve a desplegar](github/pages.md#cuando-el-sitio-no-se-vuelve-a-desplegar)

!!! check "Resultado"
    Al fusionar un pull request, la rama `scores` recibe una clasificación nueva sin
    que nadie tenga que lanzar nada a mano, y `main` no cambia.

---

### 📌 **T5.5 — El marcador a la vista**

**Requisito:** 4.2

La página incorpora una pantalla de marcador que descarga `leaderboard.json` y
dibuja la tabla, con la puntuación y el tiempo de cada bot. Esa pantalla no juega
ninguna partida: se limita a representar los datos de un archivo que el despliegue
ha copiado de la rama `scores` y ha dejado junto a la página. La descarga se
hace con `{ cache: "no-store" }`, porque de lo contrario el navegador puede mostrar
sin avisar la copia del día anterior de un archivo que se actualizó hace una hora.

La pantalla contempla también el caso vacío. Antes de la primera evaluación el
archivo puede no existir todavía, y la página debe decirlo con un mensaje en lugar
de fallar.

**Referencias.**
[Cargar datos sin backend](web-app/static-web/html-js.md#cargar-datos-sin-backend)

!!! check "Resultado"
    Existe un marcador público, y un bot recién fusionado aparece clasificado
    cuando terminan la evaluación y el despliegue, sin que nadie haya intervenido.

!!! success "Fin del Paso 5"
    El proyecto ya se ejecuta solo. Un pull request añade un bot, las
    comprobaciones dicen si es válido, la evaluación lo clasifica y la página
    enseña el resultado.

---

## Paso 6 — Entregarlo

El proyecto funciona, pero todavía no está entregado. Queda cómo lo recibe
alguien que llega de fuera: qué ve primero, si puede ponerlo en marcha por su
cuenta y si el equipo sabe defender las decisiones que ha tomado.

---

### 📌 **T6.1 — El README como portada**

**Requisito:** 5.1

El `README` cabe en una pantalla y contiene lo esencial: qué es el juego, una
imagen o una animación corta de alguien jugando, un enlace a la página jugable, un
enlace a la documentación, cómo instalarlo, cómo añadir un bot y la licencia.
Arriba del todo van las insignias de las pruebas y de la construcción de la
documentación.

El `README` es el tráiler del proyecto, no su documentación. Todo lo que ocupe más
de un párrafo vive en el [sitio de documentación](documentation/index.md) y se
enlaza desde aquí. Un `README` que crece más allá de dos pantallas es un sitio de
documentación intentando escaparse.

**Referencias.** [Documentar un proyecto](documentation/documentation.md)

!!! check "Resultado"
    Una persona ajena al proyecto entiende de qué se trata en treinta segundos y
    sabe exactamente dónde tiene que pulsar a continuación.

---

### 📌 **T6.2 — Un clon limpio siguiendo las propias instrucciones**

**Requisitos:** 1.1, 2.3 y 5.1

Alguien del equipo clona el repositorio desde cero en otra máquina, o al menos en
un directorio nuevo con un entorno virtual nuevo, y hace exactamente lo que dicen
el `README` y el tutorial de bots. Escribe los comandos tal y como están
publicados, no arregla nada de memoria por el camino y anota todo lo que falla.

El clon limpio saca a la luz el paso que nadie llegó a escribir, porque todo el
equipo lo tiene instalado desde la segunda semana. Es la única forma de comprobar
si las instrucciones publicadas le sirven a quien no conoce el proyecto.

**Referencias.**
[Instalación y uso](python-library/installation-and-usage.md)

!!! check "Resultado"
    Un clon limpio llega hasta una partida terminada y hasta un bot que funciona,
    usando únicamente lo que está escrito en la documentación.

---

### 📌 **T6.3 — Saber explicarlo**

**Requisitos:** todos

Cada requisito se comprueba en la defensa. El equipo repasa la lista y prepara, para
cada uno, qué va a enseñar: una URL, un comando, una prueba o un pull request.

Después localiza cada decisión que podría haberse tomado en otra dirección: la
representación del estado, el tamaño de la interfaz de jugador, qué le está
permitido ver a un bot, la fórmula de la puntuación, el algoritmo de búsqueda
elegido o el uso de Pages en lugar de Streamlit. Para cada una, alguien del equipo
debe ser capaz de explicar por qué se decidió así, también cuando el código lo haya
escrito una herramienta de IA.

Cuando el motivo no resulta evidente leyendo el código, se escribe junto al código
o en la página de documentación donde alguien iría a buscarlo. Un comentario que
explica *por qué* algo es como es sobrevive a todos los comentarios que explican
*qué* hace.

!!! check "Resultado"
    Para cualquier parte del proyecto, alguien del equipo responde a la pregunta
    «¿por qué está construido así?» con un motivo concreto.

---

**Siguiente:** [Git](git/index.md) · [GitHub](github/index.md) · [Librería Python](python-library/index.md) · [Aplicación web](web-app/index.md) · [Documentación](documentation/index.md) — las cinco secciones, a fondo.

**También:** [El juego](../game/index.md)
