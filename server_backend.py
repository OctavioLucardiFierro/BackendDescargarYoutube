import os
import uuid
import shutil
import threading

from flask import Flask, request, jsonify, send_file, after_this_request
from flask_cors import CORS

import DescargarVideos

app = Flask(__name__)
# Exponemos Content-Disposition para que el front pueda leer el nombre real del archivo.
CORS(app, expose_headers=["Content-Disposition"])

# Estado en memoria de cada descarga. Requiere que gunicorn corra con un solo
# worker (ver Dockerfile: --workers 1 --threads N), si no cada worker tendria
# su propio diccionario y el /progreso no encontraria el job.
jobs = {}
jobs_lock = threading.Lock()

BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")


def _set(job_id, **kwargs):
    with jobs_lock:
        if job_id in jobs:
            jobs[job_id].update(kwargs)


def _get(job_id):
    with jobs_lock:
        job = jobs.get(job_id)
        return dict(job) if job else None


def _run_download(job_id, formato, link):
    outdir = os.path.join(BASE_DIR, job_id)

    def hook(d):
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            downloaded = d.get("downloaded_bytes", 0)
            progress = round(downloaded / total * 100, 1) if total else 0
            _set(job_id, status="descargando", progress=progress)
        elif status == "finished":
            # Termino la descarga cruda; queda el merge/conversion (ffmpeg).
            _set(job_id, status="procesando", progress=100)

    try:
        os.makedirs(outdir, exist_ok=True)
        filepath = DescargarVideos.CentroDescargas(formato, link, outdir=outdir, progress_hook=hook)
        _set(job_id, status="listo", progress=100,
             filepath=filepath, filename=os.path.basename(filepath))
    except Exception as e:
        shutil.rmtree(outdir, ignore_errors=True)
        _set(job_id, status="error", error=str(e))


@app.route("/descargar", methods=["POST"])
def descargar():
    data = request.get_json(silent=True) or {}
    link = data.get("link")
    formato = data.get("formato")

    if not formato:
        return jsonify({"status": "error", "mensaje": "Falta el formato"}), 400
    if not link:
        return jsonify({"status": "error", "mensaje": "Falta el link"}), 400

    job_id = uuid.uuid4().hex
    with jobs_lock:
        jobs[job_id] = {"status": "iniciando", "progress": 0,
                        "filepath": None, "filename": None, "error": None}

    threading.Thread(target=_run_download, args=(job_id, formato, link), daemon=True).start()
    return jsonify({"job_id": job_id})


@app.route("/progreso/<job_id>", methods=["GET"])
def progreso(job_id):
    job = _get(job_id)
    if not job:
        return jsonify({"status": "error", "mensaje": "Job no encontrado"}), 404
    return jsonify({
        "status": job["status"],
        "progress": job["progress"],
        "filename": job["filename"],
        "error": job["error"],
    })


@app.route("/archivo/<job_id>", methods=["GET"])
def archivo(job_id):
    job = _get(job_id)
    if not job:
        return jsonify({"status": "error", "mensaje": "Job no encontrado"}), 404
    if job["status"] != "listo":
        return jsonify({"status": "error", "mensaje": "El archivo todavia no esta listo"}), 409
    if not job["filepath"] or not os.path.exists(job["filepath"]):
        return jsonify({"status": "error", "mensaje": "Archivo no encontrado"}), 404

    outdir = os.path.join(BASE_DIR, job_id)

    @after_this_request
    def cleanup(response):
        # Borramos el archivo y el job una vez servida la respuesta.
        try:
            shutil.rmtree(outdir, ignore_errors=True)
        finally:
            with jobs_lock:
                jobs.pop(job_id, None)
        return response

    return send_file(job["filepath"], as_attachment=True, download_name=job["filename"])


@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=5000, threaded=True)
