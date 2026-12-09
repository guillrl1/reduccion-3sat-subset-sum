"""Reducción 3-SAT -> SUBSET-SUM. Uso: python reduccion_compacta.py entrada.json [-o salida.json]"""

import argparse
import sys
from itertools import product
from pathlib import Path

from pydantic import BaseModel, Field, model_validator


class Formula3SAT(BaseModel):
    num_variables: int = Field(gt=0)
    clausulas: list[tuple[int, int, int]]

    @model_validator(mode="after")
    def comprobar(self):
        if not self.clausulas:
            raise ValueError("Tiene que existir al menos una cláusula")
        if len(self.clausulas) != len({frozenset(c) for c in self.clausulas}):
            raise ValueError("Las cláusulas no se pueden repetir")
        for c in self.clausulas:
            if len({abs(x) for x in c}) != 3:
                raise ValueError(
                    "En cada cláusula tienen que haber tres variables distintas"
                )
            for var in c:
                abs_var = abs(var)
                if abs_var == 0 or abs_var > self.num_variables:
                    raise ValueError(f"Variable no válida: {var}")
        return self

    def __str__(self):
        return " ∧ ".join(
            "(" + " ∨ ".join(f"{'' if x > 0 else '¬'}x{abs(x)}" for x in c) + ")"
            for c in self.clausulas
        )


class InstanciaSubsetSum(BaseModel):
    numeros: list[int]
    objetivo: int


def list_to_int(l: list[int]):
    return int("".join(map(str, l)))


def reducir(f: Formula3SAT):
    n, m, nums = f.num_variables, len(f.clausulas), []
    for var_index in range(n):
        n_part = [0] * n
        n_part[var_index] = 1
        m_part_true = [0] * m
        m_part_false = [0] * m
        for i, c in enumerate(f.clausulas):
            for var in c:
                if abs(var) == var_index + 1:
                    if var < 0:
                        m_part_false[i] = 1
                    else:
                        m_part_true[i] = 1
        nums.append(list_to_int(n_part + m_part_true))
        nums.append(list_to_int(n_part + m_part_false))
    for c in range(m - 1, -1, -1):
        nums.append(10**c)
        nums.append(10**c)
    return InstanciaSubsetSum(
        numeros=nums,
        objetivo=int("1" * n + "3" * m),
    )


def mostrar(f: Formula3SAT, inst: InstanciaSubsetSum):
    """Imprime la tabla de la reducción y comprueba por fuerza bruta que 3-SAT y
    SUBSET-SUM dan la misma respuesta (solo para fórmulas pequeñas)."""
    n, m = f.num_variables, len(f.clausulas)
    columnas = [f"x{i}" for i in range(1, n + 1)] + [f"C{j}" for j in range(1, m + 1)]
    # Etiquetas en el mismo orden en que reducir() genera los números.
    etiquetas = [f"{p}{i}" for i in range(1, n + 1) for p in "yz"]
    etiquetas += [f"relleno C{j}" for j in range(1, m + 1) for _ in range(2)]

    def fila(etiqueta, numero):
        digitos = "".join(d.rjust(4) for d in str(numero).zfill(n + m))
        return f"{etiqueta:<12}{digitos}   = {numero:>{n + m}}"

    lineas = [f"Fórmula: {f}", "", " " * 12 + "".join(c.rjust(4) for c in columnas)]
    lineas += [fila(e, x) for e, x in zip(etiquetas, inst.numeros, strict=True)]
    lineas += ["-" * (12 + 4 * (n + m) + 5 + n + m), fila("t", inst.objetivo)]

    # 3-SAT: probar todas las asignaciones posibles.
    satisfacible = any(
        all(any(a[abs(x) - 1] == (x > 0) for x in c) for c in f.clausulas)
        for a in product([False, True], repeat=n)
    )
    # SUBSET-SUM: calcular todas las sumas alcanzables sin pasarse del objetivo.
    sumas = {0}
    for x in inst.numeros:
        sumas |= {s + x for s in sumas if s + x <= inst.objetivo}
    lineas += [
        "",
        f"3-SAT satisfacible:            {'sí' if satisfacible else 'no'}",
        f"SUBSET-SUM tiene subconjunto:  {'sí' if inst.objetivo in sumas else 'no'}",
    ]
    # Va por stderr para no mezclarse con el JSON cuando este sale por pantalla.
    print("\n".join(lineas), file=sys.stderr)


if __name__ == "__main__":
    p = argparse.ArgumentParser(
        description="Reduce una fórmula 3-SAT (JSON) a una instancia de SUBSET-SUM (JSON)."
    )
    p.add_argument("entrada", type=Path, help="fichero JSON con la fórmula 3-SAT")
    p.add_argument(
        "-o",
        "--salida",
        type=Path,
        help="fichero JSON de salida (por defecto, la pantalla)",
    )
    p.add_argument(
        "--mostrar",
        action="store_true",
        help="muestra la tabla de la reducción y la comprueba por fuerza bruta",
    )
    args = p.parse_args()
    try:
        formula = Formula3SAT.model_validate_json(
            args.entrada.read_text(encoding="utf-8")
        )
    except (OSError, ValueError) as error:
        sys.exit(f"Error al leer {args.entrada}: {error}")
    instancia, texto = (i := reducir(formula)), i.model_dump_json(indent=2)
    print(texto) if args.salida is None else (
        args.salida.write_text(texto + "\n", encoding="utf-8"),
    )
    if args.mostrar:
        mostrar(formula, instancia)
