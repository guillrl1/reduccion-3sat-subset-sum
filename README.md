# Reducción polinómica de 3-SAT a SUBSET-SUM

Implementación en Python de la reducción clásica (Sipser) de **3-SAT** a
**SUBSET-SUM**. Muestra que SUBSET-SUM es NP-completo. El programa recibe una
fórmula 3-SAT en JSON y genera la instancia de SUBSET-SUM equivalente, también
en JSON.

## Los problemas

- **3-SAT**: dada una fórmula en forma normal conjuntiva con exactamente 3
  literales por cláusula, ¿existe una asignación de verdad que la satisfaga?
- **SUBSET-SUM**: dado un conjunto de números naturales `S` y un objetivo `t`,
  ¿existe un subconjunto de `S` que sume exactamente `t`?

## La reducción

Dada una fórmula con `n` variables y `m` cláusulas, se construyen números en
base 10 de `n + m` dígitos. Cada dígito es una columna: primero una por
variable (`x1 … xn`) y después una por cláusula (`C1 … Cm`).

| Número         | Columna de `xi` | Columnas de cláusula                       |
|----------------|-----------------|--------------------------------------------|
| `y_i`          | 1               | 1 en cada cláusula que contiene `xi`       |
| `z_i`          | 1               | 1 en cada cláusula que contiene `¬xi`      |
| relleno de `Cj` (×2) | 0         | 1 solo en la columna de `Cj`               |
| objetivo `t`   | 1               | 3                                          |

- El **1** de cada columna de variable obliga a elegir exactamente uno de
  `y_i` (xi verdadera) o `z_i` (xi falsa).
- El **3** de cada columna de cláusula solo se alcanza si al menos un literal
  de la cláusula es verdadero, porque los dos números de relleno aportan como
  mucho 2.
- Ninguna columna suma más de 5 (3 literales + 2 rellenos), así que en base 10
  **no hay acarreos** y cada columna se analiza por separado.

Se generan `2n + 2m` números de `n + m` dígitos, por lo que el tamaño de la
salida es `O((n + m)²)`: la reducción es **polinómica**.

### Ejemplo

Para `(x1 ∨ x2 ∨ ¬x3) ∧ (¬x1 ∨ x2 ∨ x3) ∧ (¬x1 ∨ ¬x2 ∨ x3)`
([`ejemplos/satisfacible.json`](ejemplos/satisfacible.json)), esto es lo que
muestra `uv run reduccion.py ejemplos/satisfacible.json --mostrar`:

```text
Fórmula: (x1 ∨ x2 ∨ ¬x3) ∧ (¬x1 ∨ x2 ∨ x3) ∧ (¬x1 ∨ ¬x2 ∨ x3)

              x1  x2  x3  C1  C2  C3
y1             1   0   0   1   0   0   = 100100
z1             1   0   0   0   1   1   = 100011
y2             0   1   0   1   1   0   =  10110
z2             0   1   0   0   0   1   =  10001
y3             0   0   1   0   1   1   =   1011
z3             0   0   1   1   0   0   =   1100
relleno C1     0   0   0   1   0   0   =    100
relleno C1     0   0   0   1   0   0   =    100
relleno C2     0   0   0   0   1   0   =     10
relleno C2     0   0   0   0   1   0   =     10
relleno C3     0   0   0   0   0   1   =      1
relleno C3     0   0   0   0   0   1   =      1
-----------------------------------------------
t              1   1   1   3   3   3   = 111333

3-SAT satisfacible:            sí
SUBSET-SUM tiene subconjunto:  sí
```

## Requisitos e instalación

El proyecto se gestiona con [uv](https://docs.astral.sh/uv/). Las dependencias
(`pydantic` y `pytest`) y la versión de Python (3.14 o superior) están en
`pyproject.toml`, y las versiones exactas en `uv.lock`.

```bash
uv sync
```

No hace falta instalar Python 3.14 a mano: si no está, `uv` lo descarga.

Sin uv, con Python 3.14 o superior:

```bash
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install pydantic pytest
```

## Uso

```bash
uv run reduccion.py ejemplos/satisfacible.json -o salida.json
```

Si se omite `-o`, el JSON resultante se escribe por pantalla. Sin uv, se usa
`python reduccion.py ...` con el entorno virtual activado.

### Ver la reducción paso a paso (`--mostrar`)

```bash
uv run reduccion.py ejemplos/satisfacible.json --mostrar
```

Además de generar el JSON, imprime la tabla de la reducción (una fila por
número, una columna por dígito; ver el [ejemplo](#ejemplo)) y comprueba por
fuerza bruta si la fórmula es satisfacible y si la instancia de SUBSET-SUM
tiene solución. Las dos respuestas deben coincidir.

- Se escribe por la salida de errores (`stderr`), así que no se mezcla con el
  JSON aunque este salga por pantalla.
- La comprobación es exponencial: solo sirve para fórmulas pequeñas. Sin
  `--mostrar`, el programa solo hace la reducción, que es polinómica.

### JSON de entrada (3-SAT)

```json
{
  "num_variables": 3,
  "clausulas": [
    [1, 2, -3],
    [-1, 2, 3],
    [-1, -2, 3]
  ]
}
```

- Un literal es un entero: `3` es `x3` y `-3` es `¬x3`.
- `num_variables` es obligatorio y debe ser mayor que 0. Puede haber variables
  que no aparezcan en ninguna cláusula.
- Cada cláusula tiene exactamente 3 literales con **3 variables distintas**
  (no se admiten `[1, 1, 2]` ni `[1, -1, 2]`).
- Debe haber al menos una cláusula y **no puede repetirse ninguna**, tampoco
  con los literales en otro orden (`[1, 2, 3]` y `[3, 2, 1]` cuentan como la
  misma).
- Todos los literales deben estar entre `-num_variables` y `num_variables`, y
  no pueden valer 0.

La entrada se valida con pydantic. Si no cumple estas reglas, o el fichero no
existe o no es JSON válido, el programa muestra el error y termina sin generar
nada.

### JSON de salida (SUBSET-SUM)

```json
{
  "numeros": [100100, 100011, 10110, 10001, 1011, 1100, 100, 100, 10, 10, 1, 1],
  "objetivo": 111333
}
```

`numeros` es el conjunto `S` (con repeticiones) y `objetivo` es `t`. Los
números van en este orden: `y1, z1, y2, z2, …, yn, zn` y después los dos
rellenos de cada cláusula, de `C1` a `Cm`.

## Tests

```bash
uv run pytest
```

`test_reduccion.py` comprueba:

- la validación de la entrada (variables fuera de rango, cláusulas repetidas,
  longitudes incorrectas…);
- los números exactos que genera la reducción en varios casos;
- que fórmulas satisfacibles dan una instancia con solución y que una fórmula
  insatisfacible da una instancia sin solución;
- una instancia de 10 variables y 10 cláusulas.

## Estructura

| Fichero               | Contenido                                                         |
|-----------------------|-------------------------------------------------------------------|
| `reduccion.py`        | Modelos `Formula3SAT` e `InstanciaSubsetSum` (pydantic), la función `reducir`, la función `mostrar` (opción `--mostrar`) y el programa de línea de comandos. |
| `test_reduccion.py`   | Tests con pytest.                                                 |
| `ejemplos/`           | Una fórmula satisfacible y otra insatisfacible, cada una con su JSON de SUBSET-SUM generado. |
| `pyproject.toml`, `uv.lock` | Dependencias y versión de Python.                           |

## Referencias

- M. Sipser, *Introduction to the Theory of Computation*, capítulo 7
  (demostración de que SUBSET-SUM es NP-completo).
