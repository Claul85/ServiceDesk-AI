# ServiceDesk AI — Proyecto Final MBIA2602

Aplicación académica de soporte técnico con **Streamlit**, API **Flask**, clasificador textual **TF-IDF + Naive Bayes**, clasificador visual **ResNet50** y **agente reactivo** (percibir → decidir → actuar). Es la continuación de los Avances 1 y 2.

## 1. Exportar los modelos del Avance 2 (obligatorio)

El archivo `.ipynb` guarda código y salidas, pero **no guarda como archivos descargables los pesos del modelo**. Abre `ServiceDesk_AI_Avance2 (4).ipynb` en Google Colab, ejecuta todas las celdas y después crea una celda al final con el contenido de `exportar_modelos_colab.py` (puedes copiarlo completo). Ejecuta la celda.

Copia desde Google Drive `Mi unidad/ServiceDesk_AI_Proyecto_Final_Modelos` estos cuatro archivos a `modelos/` de este proyecto:

- `texto.joblib` — vectorizador y Naive Bayes ajustados.
- `stopwords.json` — exactamente las stopwords del preprocesamiento, conservando «no».
- `vision.keras` — ResNet50 entrenado.
- `clases.json` — orden exacto de las cuatro categorías.

**No inventar pesos ni usar otro orden de clases.** Si se actualiza el entrenamiento, vuelve a exportar todos los archivos. Atención: `vision.keras` puede ser grande; GitHub tiene límite de 100 MB por archivo. Consulta Git LFS o almacenamiento compatible si supera el límite, y adapta la descarga controlada al iniciar la API. No subir capturas con datos privados.

## 2. Instalar en Windows

Instala Python con versión compatible con TensorFlow. Abre PowerShell en esta carpeta:

```powershell
python -m pip install -r requirements-api.txt
python -m pip install -r requirements.txt
```

Para lanzar **Flask**, en PowerShell:

```powershell
$env:API_TOKEN="CAMBIA_ESTA_CLAVE_LARGA"
$env:UMBRAL_VISUAL="0.60"
python -m waitress --listen=127.0.0.1:5000 api:app
```

El umbral `0.60` es **solo demostrativo**, no validado estadísticamente. En otra terminal configura `.streamlit/secrets.toml` tomando como ejemplo `.streamlit/secrets.example.toml` con el mismo token. Luego inicia:

```powershell
python -m streamlit run app.py
```

Prueba `http://127.0.0.1:5000/salud` y `http://localhost:8501`.

## 3. Desplegar

1. Sube el código al repositorio GitHub (sin secretos ni datos privados). **No declares que la publicación funciona sin probarla.**
2. Hospeda Flask en un host que permanezca encendido, con los archivos de modelo presentes y TLS vía túnel. Ejecuta `cloudflared tunnel --url http://127.0.0.1:5000` para una **demostración temporal**.
3. Copia la URL HTTPS de Cloudflare Tunnel.
4. En [Streamlit Community Cloud](https://share.streamlit.io/), crea aplicación desde GitHub apuntando a `app.py`.
5. En **Settings → Secrets** de la aplicación coloca `API_URL="https://...trycloudflare.com"` y `API_TOKEN="..."`, con el token que usa Flask.
6. Desde un dispositivo externo verifica texto, imagen y texto+imagen. Toma capturas del despliegue **sin mostrar secretos**.

**Advertencia:** Quick Tunnel cambia de URL cuando se reinicia y deja de servir cuando se apaga el host. Para la evaluación final, el host debe seguir en funcionamiento o se necesita túnel administrado + host permanente.

## 4. Arquitectura

```text
Usuario (consulta e imagen)
     ↓
Streamlit (app.py) → POST /predecir + X-API-Key
     ↓
Flask (api.py) → AgenteServiceDesk (agente.py)
                          ├→ NLP (preprocesamiento + TF-IDF + Naive Bayes)
                          └→ Visión (ResNet50)
                          ↓
                    Reglas + orientación + advertencias
     ↓
Respuesta JSON → Streamlit → Usuario
```

## 5. Pruebas y evidencias

```powershell
python -m unittest discover -s pruebas
```

Registra **P01** texto conocido, **P02** imagen, **P03** ambos, **P04** vacío, **P05** imagen inválida, **P06** API apagada, **P07** imagen ambigua, **P08** URL externa. Documenta resultado esperado, real, latencia y aprobado/fallido. Para métricas del clasificador reporta las evaluaciones del notebook; **no declares una métrica de chatbot independiente si no has realizado esa prueba**.

## 6. Limitaciones y ética

- Entrenamiento original del Avance 2: 25 consultas, 14 imágenes; el resultado previo del notebook fue 80% de accuracy NLP y 50% visual, **muestras pequeñas**. El modelo visual se validó y evaluó sobre las mismas cuatro imágenes.
- Las probabilidades de los clasificadores no garantizan precisión ni están calibradas.
- No retiene capturas ni texto de usuarios en registros de aplicación; no envíes contraseñas, tokens ni identificadores reales.
- El agente no desbloquea cuentas ni efectúa cambios. Solicita ayuda humana si hay discrepancias.
- Se recomienda ampliar datasets y mantener pruebas independientes para producir evidencia concluyente.
