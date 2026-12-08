"""Casos de uso de los módulos M2 Pedidos y M3 Cocina."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from app.calculo import CalculadoraIGV
from app.dominio import (DetallePedido, EstadoPlato, Pedido, Presupuesto,
                         RecursoNoEncontradoError, ReglaNegocioError)
from app.repositorio import RepositorioEnMemoria

Reloj = Callable[[], datetime]


@dataclass(frozen=True)
class LineaPedido:
    id_plato: int
    cantidad: int


class PedidoServicio:
    """M2 – HU04 registrar pedido con hora; HU05 presupuesto con IGV."""

    def __init__(self, repo: RepositorioEnMemoria, calculadora: CalculadoraIGV, reloj: Reloj):
        self.repo = repo
        self.calculadora = calculadora
        self.reloj = reloj

    def registrar_pedido(self, numero_mesa: int, dni_camarero: str, lineas: list[LineaPedido]) -> Pedido:
        if not lineas:
            raise ReglaNegocioError("El pedido debe tener al menos un plato")
        with self.repo.lock:
            pedido = Pedido(self.repo.siguiente_id_pedido(), numero_mesa, dni_camarero, self.reloj())
            for linea in lineas:
                pedido.agregar_plato(self.repo.siguiente_id_detalle(), self._buscar_plato(linea.id_plato),
                                     linea.cantidad)
            return self.repo.guardar_pedido(pedido)

    def calcular_presupuesto(self, id_pedido: int) -> Presupuesto:
        pedido = self.repo.buscar_pedido(id_pedido)
        if pedido is None:
            raise RecursoNoEncontradoError("Pedido", id_pedido)
        subtotal = pedido.calcular_subtotal()
        igv = self.calculadora.calcular_igv(subtotal)
        return Presupuesto(pedido.id, pedido.numero_mesa, subtotal, igv, subtotal + igv)

    def _buscar_plato(self, id_plato: int):
        plato = self.repo.buscar_plato(id_plato)
        if plato is None:
            raise RecursoNoEncontradoError("Plato", id_plato)
        return plato
