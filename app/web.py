"""Capa web (Flask): páginas para el camarero y la cocina, y API REST."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from flask import Flask, jsonify, render_template, request

from app.calculo import CalculadoraIGV
from app.dominio import RecursoNoEncontradoError, ReglaNegocioError
from app.repositorio import RepositorioEnMemoria, carta_inicial
from app.servicios import CocinaServicio, LineaPedido, PedidoServicio

VERSION = "1.0.0"
LIMA = timezone(timedelta(hours=-5))


def reloj_lima() -> datetime:
    return datetime.now(LIMA)


def _plato_json(p):
    return {"id": p.id, "nombre": p.nombre, "precio": str(p.precio), "categoria": p.categoria,
            "requiere_cocina": p.requiere_cocina}


def _detalle_json(d):
    return {"id": d.id, "plato": d.plato.nombre, "cantidad": d.cantidad, "estado": d.estado.value,
            "subtotal": str(d.subtotal),
            "hora_fin": d.hora_fin.strftime("%H:%M") if d.hora_fin else None}


def _presupuesto_json(p):
    return {"id_pedido": p.id_pedido, "mesa": p.numero_mesa, "subtotal": str(p.subtotal),
            "igv": str(p.igv), "total": str(p.total)}


def _leer_pedido(datos: dict):
    try:
        mesa = int(datos["mesa"])
        dni = str(datos["dni"]).strip()
        lineas = [LineaPedido(int(l["id_plato"]), int(l["cantidad"])) for l in datos["lineas"]]
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("Se esperaba {mesa, dni, lineas: [{id_plato, cantidad}]}") from error
    return mesa, dni, lineas


def create_app(repo: RepositorioEnMemoria | None = None, reloj=reloj_lima) -> Flask:
    app = Flask(__name__)
    repo = repo or RepositorioEnMemoria(carta_inicial())
    pedidos = PedidoServicio(repo, CalculadoraIGV(), reloj)
    cocina = CocinaServicio(repo, reloj)

    @app.errorhandler(ReglaNegocioError)
    def regla_negocio(error):
        return jsonify(error=str(error)), 422

    @app.errorhandler(RecursoNoEncontradoError)
    def no_encontrado(error):
        return jsonify(error=str(error)), 404

    @app.errorhandler(ValueError)
    def solicitud_invalida(error):
        return jsonify(error=str(error)), 400

    # ---------- Páginas ----------
    @app.get("/")
    def pagina_camarero():
        return render_template("camarero.html", platos=repo.listar_platos(), version=VERSION)

    @app.get("/cocina")
    def pagina_cocina():
        return render_template("cocina.html", version=VERSION)

    # ---------- API ----------
    @app.get("/health")
    def health():
        return jsonify(status="UP", version=VERSION)

    @app.get("/api/platos")
    def listar_platos():
        return jsonify([_plato_json(p) for p in repo.listar_platos()])

    @app.post("/api/pedidos")
    def registrar_pedido():
        datos = request.get_json(silent=True)
        if not isinstance(datos, dict):
            raise ValueError("El cuerpo debe ser JSON")
        pedido = pedidos.registrar_pedido(*_leer_pedido(datos))
        respuesta = {"id": pedido.id, "mesa": pedido.numero_mesa,
                     "hora_pedido": pedido.hora_pedido.strftime("%H:%M"),
                     "detalles": [_detalle_json(d) for d in pedido.detalles],
                     "presupuesto": _presupuesto_json(pedidos.calcular_presupuesto(pedido.id))}
        return jsonify(respuesta), 201

    @app.get("/api/pedidos/<int:id_pedido>/presupuesto")
    def presupuesto(id_pedido):
        return jsonify(_presupuesto_json(pedidos.calcular_presupuesto(id_pedido)))

    @app.get("/api/cocina/pizarra")
    def pizarra():
        return jsonify([{"id_detalle": i.id_detalle, "mesa": i.numero_mesa, "plato": i.plato,
                         "cantidad": i.cantidad, "hora_pedido": i.hora_pedido.strftime("%H:%M")}
                        for i in cocina.obtener_pizarra()])

    @app.post("/api/cocina/detalles/<int:id_detalle>/listo")
    def marcar_listo(id_detalle):
        return jsonify(_detalle_json(cocina.marcar_plato_listo(id_detalle)))

    @app.get("/api/mesas/<int:mesa>/listos")
    def platos_listos(mesa):
        return jsonify([_detalle_json(d) for d in cocina.consultar_platos_listos(mesa)])

    return app
