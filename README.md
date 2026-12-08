# Restaurante Web – Pedidos y Cocina

Aplicación web básica del caso **Software "Restaurante"** (Construcción de Software – ASUC00947, Universidad Continental).
Implementa los módulos **M2 Pedidos** y **M3 Cocina** definidos en el PA2 y construidos en el PA3:

| Historia | Funcionalidad | Dónde |
|---|---|---|
| HU04 | Registrar el pedido de una mesa con su hora | Página **Camarero** · `POST /api/pedidos` |
| HU05 | Presupuesto inicial con IGV (18 %) | Página **Camarero** · `GET /api/pedidos/<id>/presupuesto` |
| HU06 | Pizarra de cocina ordenada por hora y mesa | Página **Cocina** · `GET /api/cocina/pizarra` |
| HU07 | Marcar plato listo con hora de fin | Página **Cocina** · `POST /api/cocina/detalles/<id>/listo` |
| RS3 | Platos listos de una mesa | Página **Camarero** · `GET /api/mesas/<n>/listos` |

Las bebidas, el pan y algunos postres no pasan por cocina: quedan **LISTO** desde el registro.

## Tecnologías

Python 3.12 · Flask 3.1 · gunicorn · pytest + pytest-cov · Docker · Git (main / develop) · GitHub Actions

## Ejecutar con Docker

```bash
docker build -t restaurante-web:1.0.0 .      # la etapa "pruebas" ejecuta pytest; si falla, no se crea la imagen
docker run -d --name restaurante -p 8000:8000 restaurante-web:1.0.0
```

Abrir http://localhost:8000 (Camarero) y http://localhost:8000/cocina (Cocina). Estado: http://localhost:8000/health

## Ejecutar sin Docker

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest                      # 41 pruebas, cobertura mínima 80 %
python wsgi.py              # http://localhost:8000
```

## Estructura

```
app/
  calculo.py       CalculadoraIGV (Decimal, ROUND_HALF_UP)
  dominio.py       Plato, Pedido, DetallePedido, EstadoPlato, reglas de negocio
  repositorio.py   Repositorio en memoria + carta inicial
  servicios.py     PedidoServicio (M2) y CocinaServicio (M3)
  web.py           Rutas Flask (páginas y API REST)
  templates/ static/
tests/             Pruebas unitarias y de integración (pytest)
Dockerfile         Imagen multietapa: pruebas -> ejecución
.github/workflows/ci.yml
```

## Flujo de ramas (Git)

- `main`: versiones estables etiquetadas (`v1.0.0`).
- `develop`: integración de funcionalidades.
- `feature/*`: una rama por funcionalidad, integrada a `develop` con `git merge --no-ff`.

```bash
git switch develop
git switch -c feature/nueva-funcionalidad
# ... commits ...
git switch develop && git merge --no-ff feature/nueva-funcionalidad
git switch main && git merge --no-ff develop && git tag -a v1.1.0 -m "..."
```

## Limitaciones

Los datos se guardan en memoria (se pierden al reiniciar el contenedor) y por eso gunicorn usa 1 *worker* con 4 hilos.
El repositorio está aislado detrás de una interfaz para reemplazarlo por MySQL (previsto en el PA2) sin cambiar los servicios.
