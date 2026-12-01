"""Validación de cédula y RNC dominicanos, sin dependencias.

    >>> from cedula_rd import es_cedula, es_rnc
    >>> es_cedula("402-0070067-5")
    True
    >>> es_rnc("131-12345-6")
    False

Las dos funciones aceptan el número con guiones, con espacios o pegado.
"""

from __future__ import annotations

from ._normalizar import normalizar
from .cedula import (
    es_cedula,
    formatear_cedula,
)
from .cedula import digito_verificador as digito_verificador_cedula
from .rnc import (
    es_rnc,
    formatear_rnc,
)
from .rnc import digito_verificador as digito_verificador_rnc

__version__ = "1.0.1"

__all__ = [
    "es_cedula",
    "es_rnc",
    "es_identificador_fiscal",
    "tipo_de_identificador",
    "formatear_cedula",
    "formatear_rnc",
    "formatear",
    "digito_verificador_cedula",
    "digito_verificador_rnc",
    "normalizar",
    "__version__",
]


def es_identificador_fiscal(valor: str | None) -> bool:
    """``True`` si ``valor`` es un RNC válido o una cédula válida.

    Es lo que quiere casi cualquier formulario que pida "RNC o cédula": las
    personas físicas registradas como contribuyentes usan su cédula en ese
    campo, y rechazarla porque tiene once dígitos en vez de nueve es un error
    frecuente.
    """
    return es_rnc(valor) or es_cedula(valor)


def tipo_de_identificador(valor: str | None) -> str | None:
    """Devuelve ``"rnc"``, ``"cedula"`` o ``None`` si no es válido ninguno.

    Sirve para decidir qué hacer después sin tener que llamar a los dos
    validadores y deducirlo.

    >>> tipo_de_identificador("402-0070067-5")
    'cedula'
    >>> tipo_de_identificador("pendiente")
    """
    if es_rnc(valor):
        return "rnc"
    if es_cedula(valor):
        return "cedula"
    return None


def formatear(valor: str | None) -> str:
    """Formatea según lo que sea: RNC si tiene nueve dígitos, cédula si once.

    :raises ValueError: si no tiene ni nueve ni once dígitos.
    """
    digitos = normalizar(valor)
    if len(digitos) == 9:
        return formatear_rnc(digitos)
    if len(digitos) == 11:
        return formatear_cedula(digitos)
    raise ValueError(
        f"se esperaban 9 dígitos (RNC) u 11 (cédula), se recibieron {len(digitos)}"
    )
