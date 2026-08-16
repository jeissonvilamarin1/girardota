FROM python:3.11-slim

# Salida sin buffer: los logs aparecen en tiempo real en Easypanel.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Instalar dependencias primero: esta capa se cachea si requirements.txt no cambia.
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# El resto del proyecto. El agente D y las tools se cargan por ruta relativa,
# asi que se necesita el arbol completo (ver .dockerignore para lo excluido).
COPY . .

# Ejecutar como usuario sin privilegios.
RUN useradd --create-home --uid 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["python", "main_chatwoot.py"]
