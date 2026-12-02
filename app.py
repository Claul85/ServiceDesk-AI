"""Interfaz web Streamlit; la inferencia se realiza mediante Flask."""
import requests
import streamlit as st

st.set_page_config(page_title="ServiceDesk AI", page_icon="🖥️", layout="centered")
st.title("🖥️ ServiceDesk AI")
st.subheader("Asistente inteligente de soporte técnico")
st.caption("Proyecto académico · NLP + ResNet50 + agente reactivo")
st.info("Describe tu problema de soporte técnico y, si lo deseas, adjunta una captura de pantalla sin datos personales.")

texto = st.text_area("Describe tu incidencia", placeholder="Ejemplo: mi cuenta está bloqueada", max_chars=1000)
imagen = st.file_uploader("Adjunta una captura (opcional)", type=["png", "jpg", "jpeg"])
if imagen is not None:
    st.image(imagen, caption="Captura seleccionada", width=340)

if st.button("Analizar incidencia", type="primary", use_container_width=True):
    if not texto.strip() and imagen is None:
        st.warning("Escribe una consulta o adjunta una imagen.")
    elif imagen is not None and imagen.size > 4 * 1024 * 1024:
        st.warning("Usa una imagen menor de 4 MB.")
    else:
        try:
            api_url = st.secrets["API_URL"].rstrip("/")
            api_token = st.secrets["API_TOKEN"]
            archivos = {"imagen": (imagen.name, imagen.getvalue(), imagen.type)} if imagen is not None else None
            with st.spinner("Analizando incidencia..."):
                r = requests.post(f"{api_url}/predecir", data={"texto": texto}, files=archivos,
                                  headers={"X-API-Key": api_token}, timeout=60)
            try:
                datos = r.json()
            except ValueError:
                st.error("La API devolvió una respuesta no válida.")
                st.stop()
            if not r.ok:
                st.error(datos.get("error", f"Error HTTP {r.status_code}"))
            else:
                st.success(datos.get("respuesta", "Consulta procesada"))
                if "intencion" in datos:
                    st.write("**Intención identificada:**", datos["intencion"])
                if "clase" in datos:
                    st.write("**Categoría de imagen:**", datos["clase"])
                    st.write("**Probabilidad estimada:**", f"{datos.get('probabilidad_visual', 0):.1%}")
                for advertencia in datos.get("alertas", []):
                    st.warning(advertencia)
                st.caption(f"Tiempo de procesamiento: {datos.get('duracion_ms', 0)} ms")
                st.caption(datos.get("aviso", ""))
        except KeyError:
            st.error("Falta configurar API_URL o API_TOKEN en Streamlit Secrets.")
        except requests.Timeout:
            st.error("La API tardó demasiado; intenta de nuevo.")
        except requests.RequestException:
            st.error("No se pudo contactar a la API. Comprueba que Flask y el túnel sigan activos.")

with st.expander("Acerca del proyecto"):
    st.write("Detecta cinco tipos de incidencias de soporte. Analiza capturas en cuatro categorías. No solicita credenciales ni realiza desbloqueos.")
