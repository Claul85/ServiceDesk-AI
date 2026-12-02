"""API REST Flask para ServiceDesk AI."""
import hmac
import logging
import os
import time
from flask import Flask, jsonify, request
from werkzeug.exceptions import RequestEntityTooLarge
from agente import AgenteServiceDesk
from inferencia import estado_modelos

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
logging.basicConfig(level=logging.INFO)

@app.get("/salud")
def salud():
    return jsonify(estado="ok", modelos=estado_modelos())

@app.post("/predecir")
def predecir():
    token = os.getenv("API_TOKEN", "")
    autorizado = request.headers.get("X-API-Key", "")
    if not token or not hmac.compare_digest(token, autorizado):
        return jsonify(error="Acceso no autorizado"), 401
    inicio = time.perf_counter()
    texto = request.form.get("texto", "").strip()
    imagen = request.files.get("imagen")
    if len(texto) > 1000:
        return jsonify(error="Máximo 1000 caracteres"), 400
    if not texto and (imagen is None or not imagen.filename):
        return jsonify(error="Escribe texto o adjunta una imagen"), 400
    if imagen is not None and imagen.filename:
        if not imagen.filename.lower().endswith((".png", ".jpg", ".jpeg")):
            return jsonify(error="Solo se aceptan imágenes PNG o JPG"), 400
    else:
        imagen = None
    try:
        agente = AgenteServiceDesk(float(os.getenv("UMBRAL_VISUAL", "0.60")))
        respuesta = agente.ejecutar(texto, imagen.stream if imagen is not None else None)
        respuesta["duracion_ms"] = round((time.perf_counter() - inicio) * 1000, 1)
        app.logger.info("Inferencia OK en %.1f ms", respuesta["duracion_ms"])
        return jsonify(respuesta)
    except (ValueError, TypeError) as exc:
        return jsonify(error=str(exc)), 400
    except FileNotFoundError:
        return jsonify(error="No se encontraron modelos exportados; consulta README"), 503
    except Exception:
        app.logger.exception("Error de inferencia")
        return jsonify(error="Servicio temporalmente no disponible"), 503

@app.errorhandler(RequestEntityTooLarge)
def muy_grande(error):
    return jsonify(error="El archivo supera el tamaño permitido (5 MB)"), 413

if __name__ == "__main__":
    app.run(port=5000, debug=False)
