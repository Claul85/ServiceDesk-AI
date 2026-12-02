"""Ejecutar al FINAL de ServiceDesk_AI_Avance2 en Colab, tras 'Ejecutar todas'.
Guarda archivos con los modelos y etiquetas exactos del Avance 2 en Drive.
"""
import json
import joblib
from pathlib import Path
from google.colab import drive

drive.mount('/content/drive')
DESTINO = Path('/content/drive/MyDrive/ServiceDesk_AI_Proyecto_Final_Modelos')
DESTINO.mkdir(exist_ok=True)

# Variables entrenadas durante el Avance 2; ejecutar en el mismo notebook.
joblib.dump({'vectorizador': vectorizador, 'modelo': modelo_texto}, DESTINO / 'texto.joblib')
(DESTINO / 'stopwords.json').write_text(json.dumps(sorted(palabras_vacias), ensure_ascii=False), encoding='utf-8')
modelo_visual.save(str(DESTINO / 'vision.keras'))
# ATENCIÓN: "categorias" en Avance 2 usa este orden; validar antes de exportar.
(DESTINO / 'clases.json').write_text(json.dumps(categorias, ensure_ascii=False), encoding='utf-8')

print('Modelos guardados en:', DESTINO)
for f in DESTINO.iterdir():
    print(f.name, round(f.stat().st_size / 1024 / 1024, 2), 'MB')
