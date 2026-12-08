"""Cálculos reutilizables del dominio (construir para reutilizar)."""
from decimal import Decimal, ROUND_HALF_UP

TASA_IGV = Decimal("0.18")
CENTIMOS = Decimal("0.01")


def redondear(monto) -> Decimal:
    """Redondea un monto en soles a 2 decimales (mitad hacia arriba)."""
    return Decimal(str(monto)).quantize(CENTIMOS, rounding=ROUND_HALF_UP)


class CalculadoraIGV:
    """Calcula el IGV del 18 % usando aritmética decimal exacta."""

    def calcular_igv(self, monto) -> Decimal:
        return redondear(Decimal(str(monto)) * TASA_IGV)
