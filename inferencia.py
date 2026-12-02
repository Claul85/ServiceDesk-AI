"""Servicio de inferencia. Carga modelos exportados del Avance 2."""
import json
from pathlib import Path
import joblib
import numpy as np
from PIL import Image, UnidentifiedImageError
from preprocesamiento import procesar_texto

BASE = Path(__file__).resolve().parent
MODELOS = BASE / "modelos"
_TEXT_CACHE = None
_VISION_CACHE = None


def estado_modelos():
    return {"texto": all((MODELOS / f).exists() for f in ("texto.joblib", "stopwords.json")),
            "vision": all((MODELOS / f).exists() for f in ("vision.keras", "clases.json"))}


def _cargar_texto():
    global _TEXT_CACHE
    if _TEXT_CACHE is None:
        paquete = joblib.load(MODELOS / "texto.joblib")  # archivos propios y confiables
        vacias = set(json.loads((MODELOS / "stopwords.json").read_text(encoding="utf-8")))
        _TEXT_CACHE = (paquete["vectorizador"], paquete["modelo"], vacias)
    return _TEXT_CACHE


def predecir_texto(texto):
    vec, modelo, vacias = _cargar_texto()
    limpio = procesar_texto(texto, vacias)
    if not limpio.strip():
        raise ValueError("La consulta no contiene palabras útiles")
    x = vec.transform([limpio])
    etiqueta = str(modelo.predict(x)[0])
    # Naive Bayes entrega probabilidades del modelo, no confianza calibrada en producción.
    probabilidad = float(np.max(modelo.predict_proba(x)[0]))
    return {"intencion": etiqueta, "probabilidad_textual": round(probabilidad, 3)}


def _cargar_vision():
    global _VISION_CACHE
    if _VISION_CACHE is None:
        from tensorflow import keras
        modelo = keras.models.load_model(MODELOS / "vision.keras", compile=False)
        clases = json.loads((MODELOS / "clases.json").read_text(encoding="utf-8"))
        _VISION_CACHE = (modelo, clases)
    return _VISION_CACHE


def predecir_imagen(archivo):
    modelo, clases = _cargar_vision()
    try:
        with Image.open(archivo) as imagen:
            imagen.verify()
        archivo.seek(0)
        with Image.open(archivo) as imagen:
            imagen = imagen.convert("RGB").resize((224, 224))
            arreglo = np.array(imagen, dtype=np.float32)[None, ...]
    except (OSError, ValueError, UnidentifiedImageError) as exc:
        raise ValueError("El archivo no es una imagen válida") from exc
    probabilidades = modelo.predict(arreglo, verbose=0)[0]
    indice = int(np.argmax(probabilidades))
    if len(clases) != len(probabilidades):
        raise RuntimeError("El orden o número de clases del modelo visual no coincide")
    return {"clase": clases[indice], "probabilidad_visual": round(float(probabilidades[indice]), 3)}
