
import os
import time
import logging
from pathlib import Path

from dotenv import load_dotenv
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException
from paramiko import Transport


# =====================================================
# COMPATIBILIDAD SSH CON ROUTERS CISCO IOS ANTIGUOS
# =====================================================

Transport._preferred_kex += ("diffie-hellman-group1-sha1",)
Transport._preferred_keys += ("ssh-rsa",)


# =====================================================
# CARGAR CREDENCIALES Y PREPARAR DIRECTORIOS
# =====================================================

ROOT_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = ROOT_DIR / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(ROOT_DIR / ".env")

SSH_USER = os.getenv("SSH_USER")
SSH_PASS = os.getenv("SSH_PASS")

if not SSH_USER or not SSH_PASS:
    raise ValueError("Faltan SSH_USER o SSH_PASS en el archivo .env")


# =====================================================
# CONFIGURACION DEL REGISTRO DE AUDITORIA
# =====================================================

ARCHIVO_LOG = LOG_DIR / "auditoria_noc.log"

logging.basicConfig(
    filename=ARCHIVO_LOG,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger("RED-ANDINA-NOC")


def registrar(mensaje, nivel="info"):

    print(mensaje)

    if nivel == "critical":
        logger.critical(mensaje)

    elif nivel == "error":
        logger.error(mensaje)

    elif nivel == "warning":
        logger.warning(mensaje)

    else:
        logger.info(mensaje)


# =====================================================
# INVENTARIO DE LOS CINCO ROUTERS
# =====================================================

routers = [
    {
        "hostname": "RTR-CORE-HUARAZ",
        "ip": "192.168.1.1"
    },
    {
        "hostname": "RTR-SUC-CARAZ",
        "ip": "192.168.1.2"
    },
    {
        "hostname": "RTR-SUC-CARHUAZ",
        "ip": "192.168.1.3"
    },
    {
        "hostname": "RTR-SUC-YUNGAY",
        "ip": "192.168.1.4"
    },
    {
        "hostname": "RTR-SUC-CHIMBOTE",
        "ip": "192.168.1.5"
    }
]


# =====================================================
# INTERFACES CONFIGURADAS QUE SE DEBEN MONITOREAR
# =====================================================

INTERFACES_MONITOREADAS = [
    "FastEthernet0/1",
    "Loopback10",
    "Loopback20",
    "Loopback30"
]


# =====================================================
# CONFIGURACION DEL MONITOREO
# =====================================================

VECINOS_ESPERADOS = {
    "192.168.1.2",
    "192.168.1.3",
    "192.168.1.4",
    "192.168.1.5"
}

CICLOS = 3
INTERVALO = 15


# =====================================================
# CONEXION SSH A LOS ROUTERS
# =====================================================

def conectar_router(router):

    dispositivo = {
        "device_type": "cisco_ios",
        "host": router["ip"],
        "username": SSH_USER,
        "password": SSH_PASS,
        "port": 22,
        "conn_timeout": 25,
        "auth_timeout": 25,
        "banner_timeout": 25,
        "fast_cli": False
    }

    return ConnectHandler(**dispositivo)


# =====================================================
# INTERPRETAR ESTADO DE UNA INTERFAZ
# =====================================================

def obtener_estado_interfaz(linea):

    partes = linea.split()

    if len(partes) < 6:
        return None

    protocolo = partes[-1]
    estado = partes[-2]

    if len(partes) >= 7 and partes[-3] == "administratively":
        estado = "administratively down"

    return estado, protocolo


# =====================================================
# TRIGGER 1: DETECCION Y AUTOREPARACION
# =====================================================

def revisar_interfaces(router):

    conexion = None

    try:

        registrar(
            f"\nConectando con {router['hostname']} "
            f"({router['ip']})..."
        )

        conexion = conectar_router(router)

        salida = conexion.send_command("show ip interface brief")

        interfaces_detectadas = set()

        for linea in salida.splitlines():

            partes = linea.split()

            if not partes:
                continue

            nombre_interfaz = partes[0]

            if nombre_interfaz not in INTERFACES_MONITOREADAS:
                continue

            interfaces_detectadas.add(nombre_interfaz)

            estado = obtener_estado_interfaz(linea)

            if estado is None:
                registrar(
                    f"No se pudo interpretar {nombre_interfaz} "
                    f"en {router['hostname']}",
                    "warning"
                )
                continue

            estado_interfaz, protocolo = estado

            if estado_interfaz == "up" and protocolo == "up":

                registrar(
                    f"OK: {router['hostname']} - "
                    f"{nombre_interfaz} UP/UP"
                )

            else:

                registrar(
                    f"ALERTA: {router['hostname']} - "
                    f"{nombre_interfaz} "
                    f"{estado_interfaz}/{protocolo}",
                    "warning"
                )

                registrar(
                    f"TRIGGER 1: intentando recuperar "
                    f"{nombre_interfaz} en {router['hostname']}"
                )

                comandos = [
                    f"interface {nombre_interfaz}",
                    "no shutdown"
                ]

                resultado = conexion.send_config_set(comandos)
                print(resultado)

                time.sleep(2)

                nueva_salida = conexion.send_command(
                    "show ip interface brief"
                )

                recuperada = False

                for nueva_linea in nueva_salida.splitlines():

                    nuevas_partes = nueva_linea.split()

                    if (
                        nuevas_partes
                        and nuevas_partes[0] == nombre_interfaz
                    ):

                        nuevo_estado = obtener_estado_interfaz(
                            nueva_linea
                        )

                        if nuevo_estado == ("up", "up"):
                            recuperada = True

                        break

                if recuperada:

                    registrar(
                        f"REPARACION EXITOSA: {router['hostname']} - "
                        f"{nombre_interfaz} UP/UP"
                    )

                else:

                    registrar(
                        f"REPARACION NO CONFIRMADA: {router['hostname']} - "
                        f"{nombre_interfaz} continua fuera de servicio",
                        "error"
                    )

        # Comprobar que todas las interfaces esperadas aparezcan
        interfaces_faltantes = (
            set(INTERFACES_MONITOREADAS) - interfaces_detectadas
        )

        for interfaz in sorted(interfaces_faltantes):

            registrar(
                f"ALERTA: {router['hostname']} - "
                f"No aparece la interfaz {interfaz} en el reporte",
                "warning"
            )

    except NetmikoTimeoutException as error:

        registrar(
            f"ROUTER INALCANZABLE: {router['hostname']} "
            f"({router['ip']}): {error}",
            "error"
        )

    except Exception as error:

        registrar(
            f"ERROR en {router['hostname']} ({router['ip']}): {error}",
            "error"
        )

    finally:

        if conexion:
            conexion.disconnect()


# =====================================================
# TRIGGER 2: VERIFICACION DE VECINOS OSPF
# =====================================================

def revisar_ospf():

    router_core = routers[0]
    conexion = None

    try:

        registrar(
            "\nComprobando vecinos OSPF del router central..."
        )

        conexion = conectar_router(router_core)

        salida = conexion.send_command("show ip ospf neighbor")

        print(salida)

        vecinos_detectados = set()

        for linea in salida.splitlines():

            partes = linea.split()

            if len(partes) < 5:
                continue

            # En show ip ospf neighbor:
            # El estado aparece antes del tiempo Dead.
            # Solo contamos vecinos en FULL o 2WAY.
            estado = partes[2]
            direccion = partes[4]

            if (
                estado.startswith("FULL")
                or estado.startswith("2WAY")
            ):

                if direccion in VECINOS_ESPERADOS:
                    vecinos_detectados.add(direccion)

        cantidad = len(vecinos_detectados)

        registrar(
            f"Vecinos OSPF activos detectados: {cantidad}/4"
        )

        if cantidad == 4:

            registrar(
                "OK: Los cuatro vecinos OSPF estan activos"
            )

        else:

            faltantes = VECINOS_ESPERADOS - vecinos_detectados

            registrar(
                f"ALERTA CRITICA OSPF: solo hay {cantidad} "
                f"de 4 vecinos activos. "
                f"Faltantes: {', '.join(sorted(faltantes))}",
                "critical"
            )

    except NetmikoTimeoutException as error:

        registrar(
            f"ERROR: No se pudo conectar al router central "
            f"para revisar OSPF: {error}",
            "error"
        )

    except Exception as error:

        registrar(
            f"ERROR durante la verificacion OSPF: {error}",
            "error"
        )

    finally:

        if conexion:
            conexion.disconnect()


# =====================================================
# EJECUCION DEL SISTEMA VIGILANTE
# =====================================================

def ejecutar_vigilante():

    registrar("==============================================")
    registrar(" RED-ANDINA TELECOM - SISTEMA VIGILANTE NOC")
    registrar("==============================================")

    for ciclo in range(1, CICLOS + 1):

        registrar(
            f"\n========== CICLO {ciclo} DE {CICLOS} =========="
        )

        # Evaluar secuencialmente los cinco routers
        for router in routers:
            revisar_interfaces(router)

        # Verificar los cuatro vecinos OSPF
        revisar_ospf()

        registrar(f"\nFinalizado el ciclo {ciclo}")

        if ciclo < CICLOS:

            registrar(
                f"Esperando {INTERVALO} segundos "
                f"para la siguiente ronda..."
            )

            time.sleep(INTERVALO)

    registrar("\n==============================================")
    registrar(" MONITOREO FINALIZADO")
    registrar(f"Bitacora: {ARCHIVO_LOG}")
    registrar("==============================================")


# =====================================================
# PUNTO DE ENTRADA
# =====================================================

if __name__ == "__main__":

    ejecutar_vigilante()
