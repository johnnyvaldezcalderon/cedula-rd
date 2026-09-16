"""Cédula de Identidad y Electoral: validación y formato.

La cédula dominicana son once dígitos. Los diez primeros identifican; el
undécimo es un dígito verificador calculado con el algoritmo de Luhn, pesos
alternados 1 y 2 empezando por 1.

    001 0000000 1
    │   │       └── dígito verificador
    │   └────────── secuencia
    └────────────── municipio de registro

El municipio no se valida aquí a propósito: los códigos han cambiado con el
tiempo y comprobarlos contra una tabla desactualizada rechaza cédulas buenas.
"""

from __future__ import annotations

from ._normalizar import normalizar
from .excepciones import CEDULAS_EXCEPTUADAS

LONGITUD = 11


def es_cedula(valor: str | None) -> bool:
    """``True`` si ``valor`` es una cédula con dígito verificador correcto.

    Acepta también las cédulas históricas de la JCE que no satisfacen el
    cálculo de Luhn pero son documentos válidos (ver :mod:`cedula_rd.excepciones`).

    >>> es_cedula("001-0000000-9")
    True
    >>> es_cedula("001-0000000-1")
    False
    >>> es_cedula("001-0075993-2")   # histórica: falla Luhn y aun así es válida
    True
    >>> es_cedula("123")
    False
    """
    digitos = normalizar(valor)
    if len(digitos) != LONGITUD:
        return False
    if digitos in CEDULAS_EXCEPTUADAS:
        return True
    return digitos[-1] == str(digito_verificador(digitos[:-1]))


def digito_verificador(primeros_diez: str) -> int:
    """Calcula el dígito verificador de los diez primeros dígitos de una cédula.

    Útil para generar cédulas de prueba y para explicar por qué una falló.

    :raises ValueError: si no recibe exactamente diez dígitos.

    >>> digito_verificador("0010000000")
    9
    """
    digitos = normalizar(primeros_diez)
    if len(digitos) != LONGITUD - 1:
        raise ValueError(
            f"se esperaban {LONGITUD - 1} dígitos, se recibieron {len(digitos)}"
        )
    total = 0
    for posicion, digito in enumerate(digitos):
        producto = int(digito) * (1 if posicion % 2 == 0 else 2)
        total += producto if producto < 10 else producto - 9
    return (10 - total % 10) % 10


def formatear_cedula(valor: str | None) -> str:
    """Devuelve la cédula en la forma con guiones ``XXX-XXXXXXX-X``.

    No valida: formatea lo que reciba, siempre que tenga once dígitos. Para
    saber si el número es correcto, usa :func:`es_cedula`.

    :raises ValueError: si no recibe exactamente once dígitos.

    >>> formatear_cedula("00100000001")
    '001-0000000-1'
    """
    digitos = normalizar(valor)
    if len(digitos) != LONGITUD:
        raise ValueError(
            f"se esperaban {LONGITUD} dígitos, se recibieron {len(digitos)}"
        )
    return f"{digitos[:3]}-{digitos[3:10]}-{digitos[10]}"
