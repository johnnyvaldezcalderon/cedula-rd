"""Cédulas históricas emitidas por la JCE que son válidas pese al dígito verificador.

No todas las cédulas en circulación satisfacen el cálculo de Luhn. Hay un grupo
de documentos antiguos, emitidos antes de que el dígito verificador se aplicara
de forma consistente, que siguen siendo identificadores legítimos y aparecen en
padrones reales.

Rechazarlas es un error clásico: el validador "funciona" en las pruebas y luego
en producción le niega el servicio a un ciudadano con una cédula perfectamente
válida, normalmente una persona mayor.

La lista procede de `hminaya/SDQ`, el validador de referencia que usa buena parte
del software dominicano, y coincide con la que se usa en los flujos de e-CF de
Juricentro.

Dos de las 33 entradas —``00000000018`` y ``11111111123``, los valores de relleno
de siempre— satisfacen el cálculo por su cuenta y no harían falta aquí. Se
conservan para no divergir de la lista original.
"""

from __future__ import annotations

CEDULAS_EXCEPTUADAS: frozenset[str] = frozenset({
    "00000000018", "11111111123", "00100759932", "00105606543", "00114272360",
    "00200123640", "00200409772", "00800106971", "01200004166", "01400074875",
    "01400000282", "03103749672", "03200066940", "03800032522", "03900192284",
    "04900026260", "05900072869", "07700009346", "00114532330", "03121982479",
    "40200700675", "40200639953", "00121581750", "00119161853", "22321581834",
    "00121581800", "09421581768", "22721581818", "90001200901", "00301200901",
    "40200452735", "40200401324", "10621581792",
})
