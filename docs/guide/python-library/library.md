# Qué es una librería

Una **librería** es un fragmento de código escrito para ser *reutilizado* por
otro código. En lugar de copiar funciones entre proyectos, las empaquetas una vez,
les das una interfaz pública clara, y dejas que cualquier proyecto las instale e
importe. `hanoiarena` —la librería que distribuye este repositorio— es una: un
motor de las Torres de Hanói, una interfaz de jugador y un evaluador de bots que un
notebook, una batería de pruebas, una GitHub Action y una página web importan
exactamente igual.

Esta página ordena el vocabulario, explica qué te aporta una librería y muestra
un ejemplo conocido a imitar.

---

## Módulo, paquete, librería, distribución

Estas cuatro palabras se usan a menudo de forma imprecisa. En Python significan
cosas concretas:

| Término | Qué es |
| --- | --- |
| **Módulo** | Un único archivo `.py`. Importarlo lo ejecuta una vez y expone sus nombres. |
| **Paquete** | Una *carpeta* de módulos importada como una unidad, normalmente marcada por un `__init__.py`. |
| **Librería** | Un paquete (o conjunto de paquetes) pensado para ser reutilizado por otro código. |
| **Distribución** | El artefacto empaquetado que instalas — lo que `pip install` descarga. |

```mermaid
flowchart LR
    M["Módulo<br/>(game.py)"] --> P["Paquete<br/>(hanoiarena/)"]
    P --> L["Librería<br/>(API reutilizable)"]
    L --> D["Distribución<br/>(pip install hanoiarena)"]
```

En este proyecto, `src/hanoiarena/` es el **paquete**, la API que expone lo
convierte en una **librería**, y `pyproject.toml` es lo que lo convierte en una
**distribución** instalable (véase [Organización](organization.md)).

---

## Qué te aporta una librería

¿Por qué empaquetar código en lugar de tener por ahí un simple `utils.py`? Una
librería te da cuatro cosas:

- **Reutilización.** Escribe las reglas del juego una vez; impórtalas desde la
  evaluación, las pruebas y el navegador sin copiar y pegar. En este proyecto eso no
  es un eslogan: las reglas nunca se reimplementan en JavaScript, porque la
  página web importa el mismo Python a través de Pyodide.
- **Una interfaz estable.** Los usuarios dependen de la API *pública*, no de los
  detalles internos. Puedes reescribir el interior libremente mientras la interfaz
  se mantenga (de eso trata [la página de la API](api.md)).
- **Versionado.** Las versiones se numeran (`0.1.0`, `0.2.0`, …), de modo que los
  usuarios pueden decir "necesito la versión 0.1" y obtener un comportamiento
  reproducible.
- **Distribución.** Un solo comando `pip install` entrega el código y sus
  dependencias a cualquiera, en cualquier lugar — incluido un notebook de Google
  Colab.

---

## Un ejemplo concreto

La forma más clara de ver qué significa "una buena librería" es usar una.
**scikit-learn** es una librería de machine learning muy usada y un modelo de
diseño agradable. La instalas una vez:

```bash
pip install scikit-learn
```

importas una pieza pequeña y bien nombrada:

```python
from sklearn.linear_model import LogisticRegression

model = LogisticRegression()
model.fit(X_train, y_train)      # entrenar
predictions = model.predict(X_test)  # usar
```

y eres productivo de inmediato, sin leer su código fuente. Qué hace buena una interfaz
así está en [API](api.md#disenar-una-api-buena).

---

**Siguiente:** [Organización](organization.md) — los archivos y carpetas que convierten este código en una librería instalable.

**También:** [Instalación y uso](installation-and-usage.md)
