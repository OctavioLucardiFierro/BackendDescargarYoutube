from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import DescargarVideos, os

app = Flask(__name__)
CORS(app)

@app.route("/descargar", methods=["POST"])
def descargar():
    data = request.get_json()
    filename = data.get("filename")  # ahora solo pasamos el nombre del archivo
    if not filename:
        return jsonify({"status": "error", "mensaje": "Falta el nombre del archivo"}), 400

    filepath = os.path.join("downloads", filename)  # carpeta donde guardas los videos
    if not os.path.exists(filepath):
        return jsonify({"status": "error", "mensaje": "Archivo no encontrado"}), 404

    return send_file(filepath, as_attachment=True, download_name=filename)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
