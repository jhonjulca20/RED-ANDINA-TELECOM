import json
import os
import requests

from pathlib import Path
from dotenv import load_dotenv


# ==========================================
# RUTAS Y VARIABLES DE ENTORNO
# ==========================================

ROOT_DIR = Path(__file__).resolve().parent.parent

ARCHIVO_JSON = ROOT_DIR / "datos" / "inventario_regional.json"
ARCHIVO_ENV = ROOT_DIR / ".env"

load_dotenv(ARCHIVO_ENV)


# ==========================================
# CONFIGURACION DE LA API
# ==========================================

URL_API = "https://httpbin.org/post"

token = os.getenv("API_TOKEN")

if not token:
    raise ValueError("No se encontro API_TOKEN en el archivo .env")

# Agregar el prefijo Bearer si todavía no está incluido
if not token.lower().startswith("bearer "):
    token = f"Bearer {token}"

HEADERS = {
    "Authorization": token,
    "Content-Type": "application/json"
}


# ==========================================
# LECTURA DEL INVENTARIO JSON
# ==========================================

def leer_inventario():

    if not ARCHIVO_JSON.exists():
        raise FileNotFoundError(
            f"No existe el archivo: {ARCHIVO_JSON}"
        )

    with open(ARCHIVO_JSON, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    return datos


# ==========================================
# ENVIO DEL REPORTE A LA API
# ==========================================

def enviar_reporte(datos):

    print("\nEnviando inventario a la API...")
    print("Destino:", URL_API)

    respuesta = requests.post(
        URL_API,
        json=datos,
        headers=HEADERS,
        timeout=30
    )

    print("\nCodigo HTTP:", respuesta.status_code)

    if respuesta.status_code == 200:

        resultado = respuesta.json()

        print("Reporte enviado correctamente.")
        print("Empresa:", datos["empresa"])
        print("Routers enviados:", datos["total_routers"])
        print("Loopbacks enviadas:", datos["total_loopbacks"])
        print("API recibio el contenido:", "json" in resultado)
        print(
            "Encabezado de autorizacion recibido:",
            "Authorization" in resultado.get("headers", {})
        )

    else:

        print("Error al enviar el reporte.")
        print("Respuesta:", respuesta.text)


# ==========================================
# PROGRAMA PRINCIPAL
# ==========================================

if __name__ == "__main__":

    print("====================================")
    print(" RED-ANDINA - ENVIO DE REPORTE API")
    print("====================================")

    try:

        inventario = leer_inventario()

        print("Inventario JSON cargado correctamente.")

        enviar_reporte(inventario)

    except requests.exceptions.RequestException as error:

        print("\nERROR DE CONEXION CON LA API:", error)

    except (ValueError, FileNotFoundError) as error:

        print("\nERROR:", error)
