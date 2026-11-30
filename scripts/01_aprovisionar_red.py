import os
from pathlib import Path

from dotenv import load_dotenv
from netmiko import ConnectHandler
from paramiko import Transport


# =====================================================
# COMPATIBILIDAD SSH CON ROUTERS CISCO IOS ANTIGUOS
# =====================================================

Transport._preferred_kex += ("diffie-hellman-group1-sha1",)
Transport._preferred_keys += ("ssh-rsa",)


# =====================================================
# CARGAR CREDENCIALES DESDE EL ARCHIVO .env
# =====================================================

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

SSH_USER = os.getenv("SSH_USER")
SSH_PASS = os.getenv("SSH_PASS")

if not SSH_USER or not SSH_PASS:
    raise ValueError(
        "Faltan SSH_USER o SSH_PASS en el archivo .env"
    )


# =====================================================
# INVENTARIO DE LOS CINCO ROUTERS Y SUS LOOPBACKS
# DIRECCIONAMIENTO OFICIAL DEL EXAMEN
# =====================================================

routers = [
    {
        "hostname": "RTR-CORE-HUARAZ",
        "ip": "192.168.1.1",
        "sede": "Huaraz",
        "loopbacks": [
            {
                "numero": 10,
                "ip": "10.1.10.1",
                "descripcion": "Huaraz - Gestion"
            },
            {
                "numero": 20,
                "ip": "10.1.20.1",
                "descripcion": "Huaraz - Clientes"
            },
            {
                "numero": 30,
                "ip": "10.1.30.1",
                "descripcion": "Huaraz - Servicios"
            }
        ]
    },
    {
        "hostname": "RTR-SUC-CARAZ",
        "ip": "192.168.1.2",
        "sede": "Caraz",
        "loopbacks": [
            {
                "numero": 10,
                "ip": "10.2.10.1",
                "descripcion": "Caraz - Gestion"
            },
            {
                "numero": 20,
                "ip": "10.2.20.1",
                "descripcion": "Caraz - Clientes"
            },
            {
                "numero": 30,
                "ip": "10.2.30.1",
                "descripcion": "Caraz - Servicios"
            }
        ]
    },
    {
        "hostname": "RTR-SUC-CARHUAZ",
        "ip": "192.168.1.3",
        "sede": "Carhuaz",
        "loopbacks": [
            {
                "numero": 10,
                "ip": "10.3.10.1",
                "descripcion": "Carhuaz - Gestion"
            },
            {
                "numero": 20,
                "ip": "10.3.20.1",
                "descripcion": "Carhuaz - Clientes"
            },
            {
                "numero": 30,
                "ip": "10.3.30.1",
                "descripcion": "Carhuaz - Servicios"
            }
        ]
    },
    {
        "hostname": "RTR-SUC-YUNGAY",
        "ip": "192.168.1.4",
        "sede": "Yungay",
        "loopbacks": [
            {
                "numero": 10,
                "ip": "10.4.10.1",
                "descripcion": "Yungay - Gestion"
            },
            {
                "numero": 20,
                "ip": "10.4.20.1",
                "descripcion": "Yungay - Clientes"
            },
            {
                "numero": 30,
                "ip": "10.4.30.1",
                "descripcion": "Yungay - Servicios"
            }
        ]
    },
    {
        "hostname": "RTR-SUC-CHIMBOTE",
        "ip": "192.168.1.5",
        "sede": "Chimbote",
        "loopbacks": [
            {
                "numero": 10,
                "ip": "10.5.10.1",
                "descripcion": "Chimbote - Gestion"
            },
            {
                "numero": 20,
                "ip": "10.5.20.1",
                "descripcion": "Chimbote - Clientes"
            },
            {
                "numero": 30,
                "ip": "10.5.30.1",
                "descripcion": "Chimbote - Servicios"
            }
        ]
    }
]


# =====================================================
# FUNCION PARA APROVISIONAR CADA ROUTER
# =====================================================

def aprovisionar_router(router):

    print(
        f"\nConectando con {router['hostname']} "
        f"({router['ip']})..."
    )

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

        comandos = []

        # Crear las tres interfaces Loopback
        for loopback in router["loopbacks"]:

            comandos.extend([
                f"interface Loopback{loopback['numero']}",
                f"description {loopback['descripcion']}",
                f"ip address {loopback['ip']} 255.255.255.255",
                "no shutdown"
            ])

        # Configurar OSPF proceso 1, área 0
        comandos.extend([
            "router ospf 1",
            "network 192.168.1.0 0.0.0.255 area 0"
        ])

        # Publicar las redes exactas de las Loopbacks
        for loopback in router["loopbacks"]:

            comandos.append(
                f"network {loopback['ip']} 0.0.0.0 area 0"
            )

        # Enviar configuracion al router
        print(f"Configurando {router['hostname']}...")

        resultado = conexion.send_config_set(comandos)

        print(resultado)

        # Guardar configuracion en NVRAM
        print("Guardando configuracion...")

        print(conexion.save_config())

        print(
            f"APROVISIONAMIENTO COMPLETADO: "
            f"{router['hostname']}"
        )

    except Exception as error:

        print(
            f"ERROR en {router['hostname']}: {error}"
        )

    finally:

        if conexion:
            conexion.disconnect()


# =====================================================
# EJECUCION SECUENCIAL DE LOS CINCO ROUTERS
# =====================================================

print(" RED-ANDINA TELECOM - APROVISIONAMIENTO")

for router in routers:
    aprovisionar_router(router)

print(" PROCESO DE APROVISIONAMIENTO FINALIZADO")