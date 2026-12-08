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


@dataclass(frozen=True)
class ItemPizarra:
    id_detalle: int
    numero_mesa: int
    plato: str
    cantidad: int
    hora_pedido: datetime


class CocinaServicio:
    """M3 – HU06 pizarra de cocina; HU07 plato listo; RS3 platos listos por mesa."""

    def __init__(self, repo: RepositorioEnMemoria, reloj: Reloj):
        self.repo = repo
        self.reloj = reloj

    def obtener_pizarra(self) -> list[ItemPizarra]:
        pendientes = [d for d in self.repo.detalles() if d.estado == EstadoPlato.EN_PREPARACION]
        pendientes.sort(key=lambda d: (d.pedido.hora_pedido, d.pedido.numero_mesa, d.id))
        return [ItemPizarra(d.id, d.pedido.numero_mesa, d.plato.nombre, d.cantidad, d.pedido.hora_pedido)
                for d in pendientes]

    def marcar_plato_listo(self, id_detalle: int) -> DetallePedido:
        with self.repo.lock:
            detalle = self.repo.buscar_detalle(id_detalle)
            if detalle is None:
                raise RecursoNoEncontradoError("Detalle de pedido", id_detalle)
            detalle.marcar_listo(self.reloj())
            return detalle

    def consultar_platos_listos(self, numero_mesa: int) -> list[DetallePedido]:
        return [d for d in self.repo.detalles()
                if d.pedido.numero_mesa == numero_mesa and d.estado == EstadoPlato.LISTO]
