"""Pruebas unitarias de CalculadoraIGV (HU05: presupuesto con IGV).

Objetivo: validar que el IGV (18 %) se calcula y redondea a 2 decimales
como lo exige la SUNAT, usando particiones de equivalencia y valores límite.
"""
from app.calculo import CalculadoraIGV


def test_igv_de_100_soles_es_18():
    # Objetivo: caso normal, monto entero
    assert CalculadoraIGV().calcular_igv(100) == 18
