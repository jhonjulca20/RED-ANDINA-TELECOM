
import xml.etree.ElementTree as ET
import json
from pathlib import Path


# ==========================================
# RUTAS DE LOS ARCHIVOS
# ==========================================

ROOT_DIR = Path(__file__).resolve().parent.parent

ARCHIVO_XML = ROOT_DIR / "datos" / "inventario_regional.xml"
ARCHIVO_JSON = ROOT_DIR / "datos" / "inventario_regional.json"


# ==========================================
# LECTURA DEL XML
# ==========================================

def leer_inventario():

    try:
        arbol = ET.parse(ARCHIVO_XML)
        raiz = arbol.getroot()

        inventario = []

        for router in raiz.findall("router"):

            hostname = router.findtext("hostname")
            ip_gestion = router.findtext("ip_gestion")
            sede = router.findtext("sede")
            modelo = router.findtext("modelo")
            total_loopbacks = router.findtext("total_loopbacks")

            # Validar que no falten campos
            if not all([
                hostname,
                ip_gestion,
                sede,
                modelo,
                total_loopbacks
            ]):
                raise ValueError(
                    "Un router tiene campos incompletos"
                )

            total_loopbacks = int(total_loopbacks)

            # Validar que cada router tenga 3 loopbacks
            if total_loopbacks != 3:
                raise ValueError(
                    f"{hostname} no tiene 3 loopbacks registradas"
                )

            # Crear estructura limpia de datos
            registro = {
                "hostname": hostname,
                "ip_gestion": ip_gestion,
                "sede": sede,
                "modelo": modelo,
                "total_loopbacks": total_loopbacks
            }

            inventario.append(registro)

        if len(inventario) != 5:
            raise ValueError(
                f"Se esperaban 5 routers y se encontraron {len(inventario)}"
            )

        return inventario

    except ET.ParseError as error:
        raise ValueError(f"Error en la estructura XML: {error}")


# ==========================================
# CONVERSION Y GENERACION DEL JSON
# ==========================================

def generar_json(inventario):

    datos_json = {
        "empresa": "RED-ANDINA TELECOM",
        "total_routers": len(inventario),
        "total_loopbacks": sum(
            router["total_loopbacks"] for router in inventario
        ),
        "routers": inventario
    }

    with open(ARCHIVO_JSON, "w", encoding="utf-8") as archivo:
        json.dump(
            datos_json,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    print("\nJSON generado correctamente:")
    print(ARCHIVO_JSON)


# ==========================================
# PROGRAMA PRINCIPAL
# ==========================================

if __name__ == "__main__":

    print("====================================")
    print(" RED-ANDINA - ETL DE INVENTARIO")
    print("====================================")

    try:

        inventario = leer_inventario()

        print(f"\nRouters validados: {len(inventario)}")

        for router in inventario:
            print(
                f"OK: {router['hostname']} - "
                f"{router['total_loopbacks']} loopbacks"
            )

        generar_json(inventario)

        print("\nTotal de routers: 5")
        print("Total de loopbacks: 15")
        print("Proceso ETL finalizado correctamente.")

    except (ValueError, FileNotFoundError) as error:

        print(f"\nERROR ETL: {error}")
