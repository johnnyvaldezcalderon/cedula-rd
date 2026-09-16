"""RNC (Registro Nacional del Contribuyente): validación y formato.

El RNC son nueve dígitos. Los ocho primeros identifican al contribuyente; el
noveno es un dígito verificador calculado en módulo 11 con los pesos
``7 9 8 6 5 4 3 2``.

El módulo 11 deja dos casos que no caben en un solo dígito, y cada
implementación los resuelve distinto. La DGII los resuelve así:

    resto 0  ->  dígito 2
    resto 1  ->  dígito 1
    resto n  ->  dígito 11 - n

Ese detalle es la causa más común de que un validador escrito de memoria
rechace RNC buenos.

Las personas físicas registradas como contribuyentes usan su cédula de once
dígitos donde un formulario pide "RNC". Para aceptar cualquiera de las dos
cosas, usa :func:`cedula_rd.es_identificador_fiscal`.
"""

from __future__ import annotations

from ._normalizar import normalizar

LONGITUD = 9
PESOS = (7, 9, 8, 6, 5, 4, 3, 2)


def es_rnc(valor: str | None) -> bool:
    """``True`` si ``valor`` es un RNC de nueve dígitos con verificador correcto.

    >>> es_rnc("131-12345-6")
    False
    >>> es_rnc("12345")
    False
    """
    digitos = normalizar(valor)
    if len(digitos) != LONGITUD:
        return False
    return digitos[-1] == str(digito_verificador(digitos[:-1]))


def digito_verificador(primeros_ocho: str) -> int:
    """Calcula el dígito verificador de los ocho primeros dígitos de un RNC.

    :raises ValueError: si no recibe exactamente ocho dígitos.
    """
    digitos = normalizar(primeros_ocho)
    if len(digitos) != LONGITUD - 1:
        raise ValueError(
            f"se esperaban {LONGITUD - 1} dígitos, se recibieron {len(digitos)}"
        )
    resto = sum(int(d) * p for d, p in zip(digitos, PESOS)) % 11
    if resto == 0:
        return 2
    if resto == 1:
        return 1
    return 11 - resto


def formatear_rnc(valor: str | None) -> str:
    """Devuelve el RNC agrupado como ``X-XX-XXXXX-X``.

    Es la forma en que se imprime en facturas y membretes. La forma canónica,
    la que se envía a la DGII, son los nueve dígitos seguidos: para eso está
    :func:`cedula_rd.normalizar`.

    :raises ValueError: si no recibe exactamente nueve dígitos.

    >>> formatear_rnc("131123456")
    '1-31-12345-6'
    """
    digitos = normalizar(valor)
    if len(digitos) != LONGITUD:
        raise ValueError(
            f"se esperaban {LONGITUD} dígitos, se recibieron {len(digitos)}"
        )
    return f"{digitos[0]}-{digitos[1:3]}-{digitos[3:8]}-{digitos[8]}"
