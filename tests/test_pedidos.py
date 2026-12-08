"""Pruebas unitarias del módulo M2 Pedidos (HU04 y HU05)."""
from decimal import Decimal

import pytest

from app.dominio import EstadoPlato, Pedido, Plato, RecursoNoEncontradoError, ReglaNegocioError
from app.servicios import LineaPedido

LOMO, CHICHA = 1, 5


def test_registra_pedido_con_hora_y_detalles(pedidos, reloj):
    # CP-01: mesa 5, 2 lomos + 1 chicha
    pedido = pedidos.registrar_pedido(5, "45879612", [LineaPedido(LOMO, 2), LineaPedido(CHICHA, 1)])
    assert pedido.id == 1
    assert pedido.hora_pedido == reloj()
    assert [d.plato.nombre for d in pedido.detalles] == ["Lomo saltado", "Chicha morada (jarra)"]


def test_presupuesto_con_igv(pedidos):
    # CP-02: subtotal 76.00, IGV 13.68, total 89.68
    pedido = pedidos.registrar_pedido(5, "45879612", [LineaPedido(LOMO, 2), LineaPedido(CHICHA, 1)])
    p = pedidos.calcular_presupuesto(pedido.id)
    assert (p.subtotal, p.igv, p.total) == (Decimal("76.00"), Decimal("13.68"), Decimal("89.68"))
    assert p.numero_mesa == 5


def test_pedido_vacio_no_se_guarda(pedidos, repo):
    # CP-03
    with pytest.raises(ReglaNegocioError, match="al menos un plato"):
        pedidos.registrar_pedido(5, "45879612", [])
    assert repo.listar_pedidos() == []


def test_plato_inexistente(pedidos):
    # CP-04
    with pytest.raises(RecursoNoEncontradoError, match="Plato con id 99"):
        pedidos.registrar_pedido(5, "45879612", [LineaPedido(99, 1)])


def test_presupuesto_de_pedido_inexistente(pedidos):
    with pytest.raises(RecursoNoEncontradoError):
        pedidos.calcular_presupuesto(123)


@pytest.mark.parametrize("mesa", [0, -1])
def test_mesa_fuera_de_rango(pedidos, mesa):
    # CP-05: valores límite de la mesa
    with pytest.raises(ReglaNegocioError, match="mesa"):
        pedidos.registrar_pedido(mesa, "45879612", [LineaPedido(LOMO, 1)])


@pytest.mark.parametrize("dni", ["", "1234567", "123456789", "4587961A"])
def test_dni_invalido(pedidos, dni):
    # CP-06: particiones inválidas del DNI
    with pytest.raises(ReglaNegocioError, match="DNI"):
        pedidos.registrar_pedido(5, dni, [LineaPedido(LOMO, 1)])


def test_cantidad_cero(pedidos):
    with pytest.raises(ReglaNegocioError, match="cantidad"):
        pedidos.registrar_pedido(5, "45879612", [LineaPedido(LOMO, 0)])


def test_bebida_queda_lista_desde_el_registro(pedidos):
    # CP-07: la chicha no requiere cocina
    pedido = pedidos.registrar_pedido(5, "45879612", [LineaPedido(CHICHA, 1)])
    assert pedido.detalles[0].estado == EstadoPlato.LISTO


def test_plato_no_disponible(reloj):
    agotado = Plato(10, "Cabrito", Decimal("38"), "Fondo", disponible=False)
    pedido = Pedido(1, 3, "45879612", reloj())
    with pytest.raises(ReglaNegocioError, match="no está disponible"):
        pedido.agregar_plato(1, agotado, 1)


@pytest.mark.parametrize("nombre, precio", [("", "10"), ("Sopa", "0"), ("Sopa", "-1")])
def test_plato_invalido(nombre, precio):
    with pytest.raises(ReglaNegocioError):
        Plato(20, nombre, Decimal(precio), "Entrada")


def test_detalles_no_se_modifican_desde_fuera(pedidos):
    pedido = pedidos.registrar_pedido(5, "45879612", [LineaPedido(LOMO, 1)])
    with pytest.raises(AttributeError):
        pedido.detalles.append("intruso")
