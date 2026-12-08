"""Cálculos reutilizables del dominio."""


class CalculadoraIGV:
    TASA_IGV = 0.18

    def calcular_igv(self, monto):
        return round(monto * self.TASA_IGV, 2)
