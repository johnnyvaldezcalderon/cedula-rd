# cedula-rd

Validación de **cédula** y **RNC** dominicanos en Python. Sin dependencias.

Es de esas cosas que todo el mundo termina escribiendo de memoria, y que casi
siempre sale mal en uno de dos sitios: el módulo 11 del RNC, o las cédulas
antiguas que no pasan el dígito verificador y aun así son documentos válidos.

```python
from cedula_rd import es_cedula, es_rnc, es_identificador_fiscal

es_cedula("001-0000000-9")      # True
es_cedula("001-0000000-1")      # False
es_rnc("1-31-12345-6")          # False

# Lo que quiere casi cualquier formulario que pida "RNC o cédula"
es_identificador_fiscal("40200700675")   # True
```

Acepta el número con guiones, con espacios o pegado. Solo cuentan las cifras
0-9: un superíndice o las cifras de otros alfabetos se ignoran.

## Instalación

```bash
pip install git+https://github.com/johnnyvaldezcalderon/cedula-rd
```

Python 3.9 o superior.

## Lo que hace bien

**El módulo 11 del RNC.** Los ocho primeros dígitos se pesan con `7 9 8 6 5 4 3 2`
y se toma módulo 11. Eso deja dos restos que no caben en un dígito, y cada quien
los resuelve como puede. La DGII los resuelve así:

| resto | dígito |
|---|---|
| 0 | 2 |
| 1 | 1 |
| n | 11 − n |

Ahí es donde falla la mayoría de los validadores escritos de memoria, y falla
callado: rechaza RNC buenos sin que nadie se entere hasta que un cliente llama.

**Las cédulas históricas.** Hay 31 cédulas emitidas por la JCE que no satisfacen
el cálculo de Luhn y siguen siendo válidas. Si tu validador las rechaza, le estás
negando el servicio a una persona real con un documento legítimo — normalmente
alguien mayor. Están en [`cedula_rd/excepciones.py`](cedula_rd/excepciones.py).

**No validar de más.** Los tres primeros dígitos de la cédula son el municipio de
registro, pero los códigos han cambiado con los años. Comprobarlos contra una
tabla vieja rechaza cédulas buenas, así que aquí no se tocan.

## API

| Función | Qué hace |
|---|---|
| `es_cedula(valor)` | `True` si es una cédula válida de 11 dígitos |
| `es_rnc(valor)` | `True` si es un RNC válido de 9 dígitos |
| `es_identificador_fiscal(valor)` | `True` si es cualquiera de los dos |
| `tipo_de_identificador(valor)` | `"cedula"`, `"rnc"` o `None` |
| `formatear(valor)` | Agrupa según la longitud |
| `formatear_cedula(valor)` | `001-0000000-9` |
| `formatear_rnc(valor)` | `1-31-12345-6` |
| `digito_verificador_cedula(diez)` | Calcula el 11.º dígito |
| `digito_verificador_rnc(ocho)` | Calcula el 9.º dígito |
| `normalizar(valor)` | Deja solo los dígitos |

Las funciones `formatear_*` y `digito_verificador_*` lanzan `ValueError` si no
reciben la cantidad de dígitos que esperan. Las de validación nunca lanzan:
devuelven `False` ante `None`, cadenas vacías o basura.

## Un detalle práctico

Las personas físicas registradas como contribuyentes usan su **cédula de 11
dígitos** donde el formulario dice "RNC". Si validas ese campo solo con `es_rnc`,
las estás rechazando. Para eso está `es_identificador_fiscal`.

## De dónde sale

Los algoritmos vienen de la implementación que corre en producción en los flujos
de facturación electrónica (e-CF) de **Juricentro Multiservicios**, contrastada
con [`hminaya/SDQ`](https://github.com/hminaya/SDQ), el validador de referencia
que usa buena parte del software dominicano.

## Pruebas

```bash
pip install pytest
pytest tests/ --doctest-modules cedula_rd/
```

En vez de una lista de números "conocidos buenos" que nadie puede verificar, las
pruebas comprueban la propiedad que debe cumplir el algoritmo —que el dígito que
calcula es el que el validador acepta— sobre un barrido amplio, y por separado
los casos que sí son datos: las excepciones históricas y los rechazos.

## Licencia

MIT — Johnny Santiago Valdez Calderón
