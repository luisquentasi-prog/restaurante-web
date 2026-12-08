"""Repositorio en memoria (patrón Repositorio). Se puede reemplazar por
una implementación con base de datos sin tocar los servicios."""
from __future__ import annotations

from decimal import Decimal
from itertools import count
from threading import Lock

from app.dominio import DetallePedido, EstadoPlato, Pedido, Plato


class RepositorioEnMemoria:
    def __init__(self, platos: list[Plato] | None = None):
        self._platos = {p.id: p for p in (platos or [])}
        self._pedidos: dict[int, Pedido] = {}
        self._seq_pedido = count(1)
        self._seq_detalle = count(1)
        self.lock = Lock()

    # Platos
    def listar_platos(self) -> list[Plato]:
        return sorted(self._platos.values(), key=lambda p: p.id)

    def buscar_plato(self, id_plato: int) -> Plato | None:
        return self._platos.get(id_plato)

    # Pedidos
    def siguiente_id_pedido(self) -> int:
        return next(self._seq_pedido)

    def siguiente_id_detalle(self) -> int:
        return next(self._seq_detalle)

    def guardar_pedido(self, pedido: Pedido) -> Pedido:
        self._pedidos[pedido.id] = pedido
        return pedido

    def buscar_pedido(self, id_pedido: int) -> Pedido | None:
        return self._pedidos.get(id_pedido)

    def listar_pedidos(self) -> list[Pedido]:
        return sorted(self._pedidos.values(), key=lambda p: p.id)

    def detalles(self):
        for pedido in self._pedidos.values():
            yield from pedido.detalles

    def buscar_detalle(self, id_detalle: int) -> DetallePedido | None:
        return next((d for d in self.detalles() if d.id == id_detalle), None)


def carta_inicial() -> list[Plato]:
    """Carta de ejemplo usada en el PA3 y en la demo."""
    return [
        Plato(1, "Lomo saltado", Decimal("32.00"), "Fondo"),
        Plato(2, "Ají de gallina", Decimal("26.00"), "Fondo"),
        Plato(3, "Ceviche clásico", Decimal("35.00"), "Entrada"),
        Plato(4, "Papa a la huancaína", Decimal("15.00"), "Entrada"),
        Plato(5, "Chicha morada (jarra)", Decimal("12.00"), "Bebida", requiere_cocina=False),
        Plato(6, "Inca Kola 500 ml", Decimal("6.50"), "Bebida", requiere_cocina=False),
        Plato(7, "Mazamorra morada", Decimal("8.25"), "Postre", requiere_cocina=False),
    ]
