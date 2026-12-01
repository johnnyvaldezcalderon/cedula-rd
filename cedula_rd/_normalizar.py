"""Normalización compartida por los dos validadores."""

from __future__ import annotations


_CIFRAS = frozenset("0123456789")


def normalizar(valor: str | None) -> str:
    """Devuelve solo los dígitos de ``valor``.

    Acepta las formas en que la gente escribe estos números de verdad: con
    guiones, con espacios, pegado, copiado de un PDF con espacios finos.

    Solo cuentan las cifras ASCII del 0 al 9. ``str.isdigit()`` también acepta
    superíndices («²») y cifras de otros alfabetos, y con ellos las validaciones
    lanzaban ``ValueError`` (``int("²")`` falla) o rechazaban un número bueno
    escrito con cifras arábigas orientales. Esos caracteres se ignoran.

    >>> normalizar("001-0000000-1")
    '00100000001'
    >>> normalizar(None)
    ''
    >>> normalizar("²001-0000000-1")
    '00100000001'
    """
    if not valor:
        return ""
    return "".join(caracter for caracter in str(valor) if caracter in _CIFRAS)
