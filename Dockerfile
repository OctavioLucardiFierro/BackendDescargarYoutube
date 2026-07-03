# Backend Flask + yt-dlp + ffmpeg para Render
FROM python:3.11-slim

# Evitar prompts y acelerar APT
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# ffmpeg para mezclar audio/video
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg \
  && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

# Render expone $PORT. Gunicorn debe bindear a ese puerto.
# 1 worker + varios threads: el estado de los jobs vive en memoria del proceso,
# asi que POST /descargar y GET /progreso deben caer en el mismo worker.
# --timeout alto porque las descargas/merge grandes tardan.
CMD gunicorn server_backend:app --bind 0.0.0.0:$PORT --workers 1 --threads 8 --timeout 600
