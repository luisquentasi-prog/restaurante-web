"""Fixtures compartidas: reloj fijo (America/Lima) y repositorio limpio por prueba."""
from datetime import datetime, timedelta, timezone

import pytest

from app.calculo import CalculadoraIGV
from app.repositorio import RepositorioEnMemoria, carta_inicial
from app.servicios import PedidoServicio

LIMA = timezone(timedelta(hours=-5))


class RelojFijo:
    """Doble de prueba del reloj: devuelve una hora conocida y se puede adelantar."""

    def __init__(self, hora: datetime):
        self.hora = hora

    def __call__(self) -> datetime:
        return self.hora

    def avanzar(self, minutos: int) -> None:
        self.hora += timedelta(minutes=minutos)


@pytest.fixture
def reloj():
    return RelojFijo(datetime(2026, 12, 8, 13, 5, tzinfo=LIMA))


@pytest.fixture
def repo():
    return RepositorioEnMemoria(carta_inicial())


@pytest.fixture
def pedidos(repo, reloj):
    return PedidoServicio(repo, CalculadoraIGV(), reloj)


@pytest.fixture
def cocina(repo, reloj):
    from app.servicios import CocinaServicio
    return CocinaServicio(repo, reloj)
