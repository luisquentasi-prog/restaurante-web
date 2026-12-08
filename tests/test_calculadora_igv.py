"""Pruebas unitarias de CalculadoraIGV (HU05: presupuesto con IGV).

Objetivo: validar que el IGV (18 %) se calcula y redondea a 2 decimales
con redondeo comercial (la mitad hacia arriba), usando particiones de
equivalencia y valores límite. Los montos llegan como texto, igual que
desde el formulario web.
"""
import pytest

from app.calculo import CalculadoraIGV


def test_igv_de_100_soles_es_18():
    # Objetivo: caso normal, monto entero
    assert format(CalculadoraIGV().calcular_igv("100"), ".2f") == "18.00"


@pytest.mark.parametrize(
    "monto, igv_esperado",
    [
        ("0.00", "0.00"),    # valor límite inferior
        ("10.55", "1.90"),   # 1.899  -> 1.90
        ("76.00", "13.68"),  # caso del PA3: 2 lomos + 1 chicha
        ("0.25", "0.05"),    # 0.045  -> 0.05 (mitad exacta)
        ("1.25", "0.23"),    # 0.225  -> 0.23 (mitad exacta)
        ("3.25", "0.59"),    # 0.585  -> 0.59 (mitad exacta)
        ("8.25", "1.49"),    # 1.485  -> 1.49 (mitad exacta)
    ],
)
def test_igv_redondea_a_dos_decimales_half_up(monto, igv_esperado):
    # Objetivo: verificar el redondeo monetario en los casos "mitad exacta"
    assert format(CalculadoraIGV().calcular_igv(monto), ".2f") == igv_esperado
