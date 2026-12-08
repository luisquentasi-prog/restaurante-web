# ---------- Etapa 1: pruebas (el build falla si alguna prueba falla) ----------
FROM python:3.12-slim AS pruebas
WORKDIR /app
COPY requirements.txt requirements-dev.txt ./
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY . .
RUN pytest -q && touch /app/.pruebas-ok

# ---------- Etapa 2: imagen de ejecución ----------
FROM python:3.12-slim AS ejecucion
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=America/Lima \
    PORT=8000
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --create-home --uid 10001 restaurante
COPY app ./app
COPY wsgi.py .
# Marca de que la etapa de pruebas terminó en verde
COPY --from=pruebas /app/.pruebas-ok /tmp/.pruebas-ok
USER restaurante
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health').status==200 else 1)"
# 1 worker: los datos se guardan en memoria; 4 hilos atienden solicitudes concurrentes
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "wsgi:app"]
