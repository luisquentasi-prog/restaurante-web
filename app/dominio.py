"""Entidades y reglas de negocio del caso Restaurante (módulos M2 y M3)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum

from app.calculo import redondear


class ReglaNegocioError(Exception):
    """Se viola una regla de negocio del restaurante."""


class RecursoNoEncontradoError(Exception):
    def __init__(self, recurso: str, identificador):
        super().__init__(f"{recurso} con id {identificador} no existe")


class EstadoPlato(str, Enum):
    EN_PREPARACION = "EN_PREPARACION"
    LISTO = "LISTO"


DNI_VALIDO = re.compile(r"^\d{8}$")


@dataclass(frozen=True)
class Plato:
    id: int
    nombre: str
    precio: Decimal
    categoria: str
    requiere_cocina: bool = True
    disponible: bool = True

    def __post_init__(self):
        if not self.nombre or not self.nombre.strip():
            raise ReglaNegocioError("El plato debe tener nombre")
        if Decimal(self.precio) <= 0:
            raise ReglaNegocioError("El precio del plato debe ser mayor que 0")


@dataclass
class DetallePedido:
    id: int
    plato: Plato
    cantidad: int
    precio_unitario: Decimal
    estado: EstadoPlato
    hora_fin: datetime | None = None
    pedido: "Pedido | None" = field(default=None, repr=False)

    @property
    def subtotal(self) -> Decimal:
        return self.precio_unitario * self.cantidad

    def marcar_listo(self, hora_fin: datetime) -> None:
        """RS: el cocinero indica en la pizarra que el plato está listo."""
        if self.estado != EstadoPlato.EN_PREPARACION:
            raise ReglaNegocioError(
                f"Solo un plato EN_PREPARACION puede marcarse como LISTO (actual: {self.estado.value})"
            )
        self.estado = EstadoPlato.LISTO
        self.hora_fin = hora_fin


class Pedido:
    def __init__(self, id: int, numero_mesa: int, dni_camarero: str, hora_pedido: datetime):
        if numero_mesa < 1:
            raise ReglaNegocioError("El número de mesa debe ser mayor o igual a 1")
        if not DNI_VALIDO.match(dni_camarero or ""):
            raise ReglaNegocioError("El DNI del camarero debe tener 8 dígitos")
        self.id = id
        self.numero_mesa = numero_mesa
        self.dni_camarero = dni_camarero
        self.hora_pedido = hora_pedido
        self._detalles: list[DetallePedido] = []

    @property
    def detalles(self) -> tuple[DetallePedido, ...]:
        return tuple(self._detalles)

    def agregar_plato(self, id_detalle: int, plato: Plato, cantidad: int) -> DetallePedido:
        if cantidad < 1:
            raise ReglaNegocioError("La cantidad debe ser mayor que 0")
        if not plato.disponible:
            raise ReglaNegocioError(f"El plato '{plato.nombre}' no está disponible")
        # Bebidas, pan, etc. no pasan por cocina: quedan listos desde el registro
        estado = EstadoPlato.EN_PREPARACION if plato.requiere_cocina else EstadoPlato.LISTO
        detalle = DetallePedido(id_detalle, plato, cantidad, Decimal(plato.precio), estado,
                                None if plato.requiere_cocina else self.hora_pedido, self)
        self._detalles.append(detalle)
        return detalle

    def calcular_subtotal(self) -> Decimal:
        return redondear(sum((d.subtotal for d in self._detalles), Decimal("0")))


@dataclass(frozen=True)
class Presupuesto:
    id_pedido: int
    numero_mesa: int
    subtotal: Decimal
    igv: Decimal
    total: Decimal
