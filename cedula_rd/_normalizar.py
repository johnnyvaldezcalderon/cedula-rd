"""Normalización compartida por los dos validadores."""

from __future__ import annotations


def normalizar(valor: str | None) -> str:
    """Devuelve solo los dígitos de ``valor``.

    Acepta las formas en que la gente escribe estos números de verdad: con
    guiones, con espacios, pegado, copiado de un PDF con espacios finos.

    >>> normalizar("001-0000000-1")
    '00100000001'
    >>> normalizar(None)
    ''
    """
    if not valor:
        return ""
    return "".join(caracter for caracter in str(valor) if caracter.isdigit())
