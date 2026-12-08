"""Pruebas unitarias del módulo M3 Cocina (HU06, HU07)."""
import pytest

from app.dominio import EstadoPlato, RecursoNoEncontradoError, ReglaNegocioError
from app.servicios import LineaPedido

LOMO, AJI, CHICHA = 1, 2, 5


def test_pizarra_ordenada_por_hora_y_sin_bebidas(pedidos, cocina, reloj):
    # CP-08: mesa 7 pide a las 13:10, mesa 2 a las 13:00 -> primero mesa 2
    reloj.avanzar(5)   # 13:10
    pedidos.registrar_pedido(7, "45879612", [LineaPedido(AJI, 1), LineaPedido(CHICHA, 1)])
    reloj.avanzar(-10)  # 13:00
    pedidos.registrar_pedido(2, "70112233", [LineaPedido(LOMO, 2)])
    pizarra = cocina.obtener_pizarra()
    assert [(i.numero_mesa, i.plato) for i in pizarra] == [(2, "Lomo saltado"), (7, "Ají de gallina")]


def test_marcar_plato_listo_registra_hora_fin(pedidos, cocina, reloj):
    # CP-09
    pedido = pedidos.registrar_pedido(5, "45879612", [LineaPedido(LOMO, 1)])
    reloj.avanzar(20)  # 13:25
    detalle = cocina.marcar_plato_listo(pedido.detalles[0].id)
    assert detalle.estado == EstadoPlato.LISTO
    assert detalle.hora_fin.strftime("%H:%M") == "13:25"
    assert cocina.obtener_pizarra() == []


def test_no_se_marca_listo_dos_veces(pedidos, cocina):
    # CP-10
    pedido = pedidos.registrar_pedido(5, "45879612", [LineaPedido(LOMO, 1)])
    cocina.marcar_plato_listo(pedido.detalles[0].id)
    with pytest.raises(ReglaNegocioError, match="EN_PREPARACION"):
        cocina.marcar_plato_listo(pedido.detalles[0].id)


def test_marcar_detalle_inexistente(cocina):
    with pytest.raises(RecursoNoEncontradoError):
        cocina.marcar_plato_listo(999)


def test_platos_listos_por_mesa(pedidos, cocina):
    p5 = pedidos.registrar_pedido(5, "45879612", [LineaPedido(LOMO, 1), LineaPedido(CHICHA, 1)])
    pedidos.registrar_pedido(6, "45879612", [LineaPedido(CHICHA, 1)])
    cocina.marcar_plato_listo(p5.detalles[0].id)
    listos = cocina.consultar_platos_listos(5)
    assert sorted(d.plato.nombre for d in listos) == ["Chicha morada (jarra)", "Lomo saltado"]
