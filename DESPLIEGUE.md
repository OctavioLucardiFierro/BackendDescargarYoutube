# Despliegue del backend en Render

Backend Flask + yt-dlp + ffmpeg. Descarga el video/audio en el servidor y lo
sirve al front. Usa un modelo de "jobs" para reportar el progreso real.

## Endpoints

- `POST /descargar`  body `{ "link": "...", "formato": "full|mp4|mp3" }` -> `{ "job_id": "..." }`
- `GET  /progreso/<job_id>` -> `{ "status", "progress", "filename", "error" }`
  - status: `iniciando | descargando | procesando | listo | error`
- `GET  /archivo/<job_id>` -> descarga el archivo (y limpia el job)
- `GET  /` -> healthcheck

## Deploy en Render (Docker)

1. Subi este repo a GitHub (rama `main`).
2. En https://render.com : **New > Web Service** y conecta el repo
   `BackendDescargarYoutube`.
3. Render detecta el `Dockerfile`. Config:
   - Runtime/Language: **Docker**
   - Plan: **Free** (o el que quieras)
   - Health Check Path: `/`
   - El start command ya esta en el Dockerfile (gunicorn con `--workers 1`).
4. Deploy. Al terminar te da una URL tipo
   `https://descargar-youtube-backend.onrender.com`.
5. Copia esa URL: la vas a poner en la variable `VITE_API_URL` del front en Netlify.

> Alternativa: **New > Blueprint** usando el `render.yaml` incluido.

## Cookies de YouTube (opcional pero recomendado)

YouTube a veces bloquea las IPs de datacenters con "confirm you're not a bot".
Si pasa, exporta tus cookies de YouTube a un `cookies.txt` (formato Netscape) y:

- Opcion A: agrega `cookies.txt` al repo (esta git-ignored por defecto; forzalo con
  `git add -f cookies.txt` solo si el repo es privado).
- Opcion B: monta el archivo como Secret File en Render y define la variable de
  entorno `COOKIES_FILE` con su ruta.

El codigo usa las cookies solo si el archivo existe; si no, funciona sin ellas.

## Nota sobre el plan Free de Render

El servicio se duerme tras inactividad: la primera peticion puede tardar ~50s en
despertar. Es normal; el front seguira mostrando el progreso una vez arranca.
