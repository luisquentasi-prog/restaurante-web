"""Pruebas de integración de la capa web con el cliente de pruebas de Flask."""
import pytest

from app.repositorio import RepositorioEnMemoria, carta_inicial
from app.web import create_app

PEDIDO = {"mesa": 5, "dni": "45879612", "lineas": [{"id_plato": 1, "cantidad": 2}, {"id_plato": 5, "cantidad": 1}]}


@pytest.fixture
def cliente(reloj):
    app = create_app(RepositorioEnMemoria(carta_inicial()), reloj)
    app.config["TESTING"] = True
    return app.test_client()


def test_health(cliente):
    r = cliente.get("/health")
    assert r.status_code == 200 and r.get_json()["status"] == "UP"


def test_paginas_cargan(cliente):
    assert "Lomo saltado" in cliente.get("/").get_data(as_text=True)
    assert "Pizarra de cocina" in cliente.get("/cocina").get_data(as_text=True)


def test_listar_platos(cliente):
    platos = cliente.get("/api/platos").get_json()
    assert len(platos) == 7 and platos[0]["precio"] == "32.00"


def test_flujo_completo_pedido_cocina(cliente, reloj):
    r = cliente.post("/api/pedidos", json=PEDIDO)
    assert r.status_code == 201
    datos = r.get_json()
    assert datos["presupuesto"] == {"id_pedido": 1, "mesa": 5, "subtotal": "76.00", "igv": "13.68", "total": "89.68"}

    pizarra = cliente.get("/api/cocina/pizarra").get_json()
    assert [i["plato"] for i in pizarra] == ["Lomo saltado"]  # la chicha no pasa por cocina

    reloj.avanzar(20)
    listo = cliente.post(f"/api/cocina/detalles/{pizarra[0]['id_detalle']}/listo").get_json()
    assert listo["estado"] == "LISTO" and listo["hora_fin"] == "13:25"
    assert cliente.get("/api/cocina/pizarra").get_json() == []
    assert len(cliente.get("/api/mesas/5/listos").get_json()) == 2
    assert cliente.get("/api/pedidos/1/presupuesto").get_json()["total"] == "89.68"


@pytest.mark.parametrize("cuerpo, codigo", [
    ({**PEDIDO, "dni": "123"}, 422),                       # regla de negocio
    ({**PEDIDO, "lineas": [{"id_plato": 99, "cantidad": 1}]}, 404),
    ({"mesa": 5}, 400),                                    # JSON incompleto
    ({**PEDIDO, "mesa": "cinco"}, 400),
])
def test_errores_de_la_api(cliente, cuerpo, codigo):
    r = cliente.post("/api/pedidos", json=cuerpo)
    assert r.status_code == codigo and "error" in r.get_json()


def test_cuerpo_no_json(cliente):
    r = cliente.post("/api/pedidos", data="hola", content_type="text/plain")
    assert r.status_code == 400


def test_marcar_listo_inexistente(cliente):
    assert cliente.post("/api/cocina/detalles/42/listo").status_code == 404
