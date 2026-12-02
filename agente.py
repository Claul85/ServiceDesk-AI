"""Agente reactivo: percibir, decidir y actuar, como en clase."""
from inferencia import predecir_texto, predecir_imagen

RESPUESTAS = {
    "problema_internet": "Verifica Wi-Fi o el cable de red; comprueba si otros equipos presentan la misma falla.",
    "problema_bloqueo": "Contacta al área de soporte para revisar el bloqueo de tu cuenta. No compartas tu contraseña.",
    "restablecer_contrasena": "Utiliza el procedimiento autorizado de recuperación de contraseña o contacta a soporte.",
    "equipo_lento": "Cierra aplicaciones que no utilices y reinicia el equipo si es posible; si continúa lento, solicita revisión.",
    "equipo_no_enciende": "Verifica alimentación, cargador y conexiones eléctricas antes de solicitar soporte."
}
ORIENTACION_VISUAL = {
    "cuenta_bloqueada": "La captura parece mostrar un bloqueo de cuenta; solicita revisión a soporte.",
    "error_conexion": "La captura parece indicar un problema de conexión; verifica red y Wi-Fi.",
    "error_windows": "La captura parece mostrar un error de Windows; registra el código y contacta a soporte.",
    "inicio_sesion": "La captura parece mostrar una pantalla normal de inicio de sesión; no confirma un bloqueo."
}
RELACIONES = {"problema_bloqueo": "cuenta_bloqueada", "problema_internet": "error_conexion"}

class AgenteServiceDesk:
    def __init__(self, umbral_visual=0.60):
        self.umbral_visual = umbral_visual

    def percibir(self, texto, imagen):
        return {"texto": (texto or "").strip(), "imagen": imagen}

    def decidir(self, entrada):
        if not entrada["texto"] and entrada["imagen"] is None:
            raise ValueError("Escribe una consulta o adjunta una imagen")
        salida = {"tipo_agente": "reactivo", "modulos": []}
        if entrada["texto"]:
            salida.update(predecir_texto(entrada["texto"]))
            salida["modulos"].append("nlp")
        if entrada["imagen"] is not None:
            salida.update(predecir_imagen(entrada["imagen"]))
            salida["modulos"].append("vision")
        return salida

    def actuar(self, salida):
        alertas = []
        partes = []
        if "intencion" in salida:
            partes.append(RESPUESTAS.get(salida["intencion"], "Describe tu consulta con más detalle."))
        if "clase" in salida:
            if salida["probabilidad_visual"] < self.umbral_visual:
                alertas.append("Predicción visual poco concluyente; proporciona otra captura o solicita revisión humana.")
            else:
                partes.append(ORIENTACION_VISUAL.get(salida["clase"], "Revisa la imagen con soporte."))
        if "intencion" in salida and "clase" in salida:
            esperado = RELACIONES.get(salida["intencion"])
            if esperado and esperado != salida["clase"]:
                alertas.append("El texto y la clasificación de la imagen no coinciden; confirma los detalles con el usuario.")
        salida["respuesta"] = " ".join(partes)
        salida["alertas"] = alertas
        salida["aviso"] = "Prototipo académico: no ejecuta cambios en cuentas ni diagnostica con certeza."
        return salida

    def ejecutar(self, texto="", imagen=None):
        return self.actuar(self.decidir(self.percibir(texto, imagen)))
