"""Pruebas de cedula_rd.

La estrategia es no depender de una lista de números "conocidos buenos" que
nadie puede verificar: se comprueba la propiedad que debe cumplir el algoritmo
—que el dígito que calcula es el que el validador acepta— sobre un barrido
amplio, y por separado los casos que sí son datos: las excepciones históricas
y los rechazos.
"""

from __future__ import annotations

import pytest

import cedula_rd
from cedula_rd import (
    digito_verificador_cedula,
    digito_verificador_rnc,
    es_cedula,
    es_identificador_fiscal,
    es_rnc,
    formatear,
    formatear_cedula,
    formatear_rnc,
    normalizar,
    tipo_de_identificador,
)
from cedula_rd.excepciones import CEDULAS_EXCEPTUADAS


# --------------------------------------------------------------------------
# normalizar
# --------------------------------------------------------------------------

@pytest.mark.parametrize("entrada, esperado", [
    ("001-0000000-1", "00100000001"),
    ("001 0000000 1", "00100000001"),
    ("00100000001", "00100000001"),
    ("  402-0070067-5  ", "40200700675"),
    ("", ""),
    (None, ""),
    ("sin dígitos", ""),
    ("RNC: 131-12345-6", "131123456"),
])
def test_normalizar(entrada, esperado):
    assert normalizar(entrada) == esperado


def test_normalizar_solo_cuenta_las_cifras_ascii():
    """Superíndices y cifras de otros alfabetos no son dígitos del número."""
    assert normalizar("\u00b2001-0000000-9") == "00100000009"
    assert normalizar("\u0660\u0660\u0661") == ""        # cifras arábigas orientales
    assert normalizar("\uff10\uff10\uff11") == ""        # cifras de ancho completo


@pytest.mark.parametrize("valor", [
    "\u00b20100000009",                    # superíndice delante: antes lanzaba ValueError
    "0\u00b2100000009",
    "\u00b2311234567",
    "\u0660" * 11,
])
def test_las_validaciones_nunca_lanzan(valor):
    assert es_cedula(valor) in (True, False)
    assert es_rnc(valor) in (True, False)
    assert es_identificador_fiscal(valor) in (True, False)
    assert tipo_de_identificador(valor) in ("cedula", "rnc", None)


# --------------------------------------------------------------------------
# Cédula
# --------------------------------------------------------------------------

def test_cedula_el_digito_calculado_es_el_que_se_acepta():
    """Propiedad central: lo que calcula el generador, lo acepta el validador."""
    for base in range(0, 10_000_000_000, 7_654_321):
        prefijo = f"{base:010d}"
        completa = prefijo + str(digito_verificador_cedula(prefijo))
        assert es_cedula(completa), completa


def test_cedula_rechaza_cualquier_otro_digito():
    prefijo = "0010000000"
    correcto = digito_verificador_cedula(prefijo)
    for candidato in range(10):
        if candidato == correcto:
            continue
        assert not es_cedula(prefijo + str(candidato))


@pytest.mark.parametrize("cedula", sorted(CEDULAS_EXCEPTUADAS))
def test_cedulas_historicas_son_validas(cedula):
    """Las cédulas antiguas de la JCE valen aunque fallen el cálculo de Luhn.

    Rechazarlas le niega el servicio a personas con documentos legítimos.
    """
    assert es_cedula(cedula)


def test_solo_dos_entradas_de_la_lista_son_redundantes():
    """31 de las 33 fallan Luhn; por eso están en la lista.

    Las dos que no la fallan son ``00000000018`` y ``11111111123``, los valores
    de relleno de siempre. Se conservan para no divergir de la lista original
    de `hminaya/SDQ`, pero no hacen falta: el cálculo ya las acepta.
    """
    redundantes = sorted(c for c in CEDULAS_EXCEPTUADAS
                         if c[-1] == str(digito_verificador_cedula(c[:-1])))
    assert redundantes == ["00000000018", "11111111123"]


@pytest.mark.parametrize("valor", [
    "", None, "123", "0010000000",          # diez dígitos: le falta uno
    "001000000012",                          # doce dígitos
    "abcdefghijk",
    "0010000000X",
])
def test_cedula_rechaza_entradas_invalidas(valor):
    assert not es_cedula(valor)


def test_cedula_acepta_separadores():
    prefijo = "0010000000"
    completa = prefijo + str(digito_verificador_cedula(prefijo))
    con_guiones = f"{completa[:3]}-{completa[3:10]}-{completa[10]}"
    assert es_cedula(con_guiones)
    assert es_cedula(con_guiones.replace("-", " "))


def test_digito_verificador_cedula_exige_diez_digitos():
    with pytest.raises(ValueError):
        digito_verificador_cedula("001")
    with pytest.raises(ValueError):
        digito_verificador_cedula("00100000001")


# --------------------------------------------------------------------------
# RNC
# --------------------------------------------------------------------------

def test_rnc_el_digito_calculado_es_el_que_se_acepta():
    for base in range(0, 100_000_000, 76_543):
        prefijo = f"{base:08d}"
        completo = prefijo + str(digito_verificador_rnc(prefijo))
        assert es_rnc(completo), completo


def test_rnc_rechaza_cualquier_otro_digito():
    prefijo = "13112345"
    correcto = digito_verificador_rnc(prefijo)
    for candidato in range(10):
        if candidato == correcto:
            continue
        assert not es_rnc(prefijo + str(candidato))


def test_rnc_resuelve_los_dos_casos_del_modulo_11():
    """Resto 0 -> 2 y resto 1 -> 1. Es donde fallan los validadores caseros."""
    vistos = set()
    for base in range(0, 100_000_000, 10_007):
        prefijo = f"{base:08d}"
        resto = sum(int(d) * p for d, p in
                    zip(prefijo, (7, 9, 8, 6, 5, 4, 3, 2))) % 11
        if resto in (0, 1):
            esperado = 2 if resto == 0 else 1
            assert digito_verificador_rnc(prefijo) == esperado
            vistos.add(resto)
    assert vistos == {0, 1}, "el barrido no cubrió los dos casos"


def test_el_digito_de_rnc_siempre_cabe_en_un_digito():
    for base in range(0, 100_000_000, 65_437):
        assert 0 <= digito_verificador_rnc(f"{base:08d}") <= 9


@pytest.mark.parametrize("valor", [
    "", None, "1234", "13112345",            # ocho dígitos: le falta uno
    "1311234567",                             # diez dígitos
    "abcdefghi",
])
def test_rnc_rechaza_entradas_invalidas(valor):
    assert not es_rnc(valor)


def test_digito_verificador_rnc_exige_ocho_digitos():
    with pytest.raises(ValueError):
        digito_verificador_rnc("131")
    with pytest.raises(ValueError):
        digito_verificador_rnc("131123456")


# --------------------------------------------------------------------------
# API combinada
# --------------------------------------------------------------------------

def test_identificador_fiscal_acepta_las_dos_formas():
    rnc = "13112345" + str(digito_verificador_rnc("13112345"))
    cedula = "0010000000" + str(digito_verificador_cedula("0010000000"))
    assert es_identificador_fiscal(rnc)
    assert es_identificador_fiscal(cedula)
    assert not es_identificador_fiscal("123456")


def test_tipo_de_identificador():
    rnc = "13112345" + str(digito_verificador_rnc("13112345"))
    cedula = "0010000000" + str(digito_verificador_cedula("0010000000"))
    assert tipo_de_identificador(rnc) == "rnc"
    assert tipo_de_identificador(cedula) == "cedula"
    assert tipo_de_identificador("pendiente") is None


def test_una_cedula_no_se_confunde_con_un_rnc():
    """Nueve y once dígitos no se solapan, así que la clasificación es limpia."""
    cedula = "0010000000" + str(digito_verificador_cedula("0010000000"))
    assert not es_rnc(cedula)


# --------------------------------------------------------------------------
# Formato
# --------------------------------------------------------------------------

def test_formatear_cedula():
    assert formatear_cedula("00100000001") == "001-0000000-1"
    assert formatear_cedula("001-0000000-1") == "001-0000000-1"


def test_formatear_rnc():
    assert formatear_rnc("131123456") == "1-31-12345-6"
    assert formatear_rnc("1-31-12345-6") == "1-31-12345-6"


def test_formatear_elige_segun_la_longitud():
    assert formatear("131123456") == "1-31-12345-6"
    assert formatear("00100000001") == "001-0000000-1"
    with pytest.raises(ValueError):
        formatear("12345")


def test_formatear_y_normalizar_son_inversas():
    for valor in ("00100000001", "131123456"):
        assert normalizar(formatear(valor)) == valor


@pytest.mark.parametrize("funcion, valor", [
    (formatear_cedula, "123"),
    (formatear_rnc, "123"),
])
def test_formatear_exige_la_longitud_correcta(funcion, valor):
    with pytest.raises(ValueError):
        funcion(valor)


# --------------------------------------------------------------------------
# Paquete
# --------------------------------------------------------------------------

def test_todo_lo_exportado_existe():
    for nombre in cedula_rd.__all__:
        assert hasattr(cedula_rd, nombre), nombre
