
import os
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from netmiko import ConnectHandler
from paramiko import Transport

# Compatibilidad SSH con routers Cisco antiguos
Transport._preferred_kex += ("diffie-hellman-group1-sha1",)
Transport._preferred_keys += ("ssh-rsa",)


# Directorio principal del proyecto
ROOT_DIR = Path(__file__).resolve().parent.parent

# Cargar credenciales desde .env
load_dotenv(ROOT_DIR / ".env")

SSH_USER = os.getenv("SSH_USER")
SSH_PASS = os.getenv("SSH_PASS")

if not SSH_USER or not SSH_PASS:
    raise ValueError("Faltan SSH_USER o SSH_PASS en el archivo .env")


# Carpeta donde se guardarán los respaldos
BACKUP_DIR = ROOT_DIR / "backups"
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

# Fecha para los nombres de los archivos
FECHA = datetime.now().strftime("%Y")


# Inventario de los cinco routers
routers = [
    {"hostname": "RTR-CORE-HUARAZ", "ip": "192.168.1.1"},
    {"hostname": "RTR-SUC-CARAZ", "ip": "192.168.1.2"},
    {"hostname": "RTR-SUC-CARHUAZ", "ip": "192.168.1.3"},
    {"hostname": "RTR-SUC-YUNGAY", "ip": "192.168.1.4"},
    {"hostname": "RTR-SUC-CHIMBOTE", "ip": "192.168.1.5"}
]


def respaldar_router(router):
    print(f"\nConectando con {router['hostname']} ({router['ip']})...")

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

    conexion = None

    try:
        conexion = ConnectHandler(**dispositivo)

        # Extraer configuración activa
        print("Obteniendo running-config...")
        configuracion = conexion.send_command("show running-config")

        archivo_config = BACKUP_DIR / (
            f"running_{router['hostname']}_{FECHA}.txt"
        )
        archivo_config.write_text(configuracion, encoding="utf-8")

        print(f"Respaldo guardado: {archivo_config.name}")

        # Extraer tabla de enrutamiento
        print("Obteniendo tabla de rutas...")
        rutas = conexion.send_command("show ip route")

        archivo_rutas = BACKUP_DIR / (
            f"rutas_{router['hostname']}_{FECHA}.txt"
        )
        archivo_rutas.write_text(rutas, encoding="utf-8")

        print(f"Respaldo guardado: {archivo_rutas.name}")

        print(f"RESPALDO COMPLETADO: {router['hostname']}")

    except Exception as error:
        print(f"ERROR en {router['hostname']}: {error}")

    finally:
        if conexion:
            conexion.disconnect()


# Ejecución secuencial de los cinco routers
for router in routers:
    respaldar_router(router)

print("\nProceso de respaldo masivo finalizado.")
