# RED-ANDINA TELECOM
## Suite de Automatización de Redes NetDevOps

### 1. Descripción del proyecto

El proyecto RED-ANDINA TELECOM tiene como objetivo automatizar la administración, configuración, supervisión y respaldo de una infraestructura de red multi-regional mediante Python, Netmiko, SSH, Docker y herramientas de integración de datos.

La infraestructura está implementada en GNS3 y está compuesta por cinco routers Cisco y un servidor Linux de automatización.

### 2. Topología de red

La topología utiliza un switch de gestión que conecta los cinco routers y el servidor RED-ANDINA-SERVER. El servidor también tiene conexión a Internet mediante un nodo NAT.

### 3. Direccionamiento IP

| Dispositivo | Dirección IP |
|---|---|
| RTR-CORE-HUARAZ | 192.168.1.1 |
| RTR-SUC-CARAZ | 192.168.1.2 |
| RTR-SUC-CARHUAZ | 192.168.1.3 |
| RTR-SUC-YUNGAY | 192.168.1.4 |
| RTR-SUC-CHIMBOTE | 192.168.1.5 |
| RED-ANDINA-SERVER | 192.168.1.100 |

### 4. Estructura del proyecto

```text
suite_redandina_netdevops/
├── backups/
├── datos/
├── logs/
├── scripts/
├── .env
├── .env.example
├── .gitignore
└── README.md
```

- **backups/**: almacena las copias de seguridad de los routers.
- **datos/**: contiene archivos de datos utilizados en los procesos de integración.
- **logs/**: almacena registros de ejecución y auditoría.
- **scripts/**: contiene los programas Python de automatización.
- **.env**: contiene las variables de entorno y credenciales privadas.
- **.env.example**: muestra las variables necesarias sin incluir secretos.
- **.gitignore**: evita que se publiquen archivos privados y temporales.
- **README.md**: documenta el proyecto y sus instrucciones.

### 5. Requisitos

- GNS3.
- Docker.
- Python 3.
- Conectividad SSH con los cinco routers.
- Bibliotecas Python:
  - Netmiko
  - Requests
  - Python-dotenv

### 6. Configuración de variables de entorno

Las credenciales y los parámetros de conexión se almacenan en `.env`.

El programa debe cargar estas variables mediante `python-dotenv`, evitando escribir contraseñas y tokens directamente en los scripts.

**Importante:** El archivo `.env` no debe publicarse en GitHub. Para compartir el proyecto se utiliza `.env.example`.

### 7. Ejecución de los scripts

Los programas se encuentran dentro de la carpeta `scripts/`. Los siguientes comandos se ejecutan desde la carpeta principal del proyecto.

**Script 01: Aprovisionamiento de red**

```bash
python scripts/01_aprovisionar_red.py
```

Configura las interfaces Loopback y el protocolo de enrutamiento OSPF en los cinco routers.

**Script 02: Respaldo masivo**

```bash
python scripts/02_backup_masivo.py
```

Obtiene las configuraciones de los routers y sus tablas de enrutamiento para almacenarlas en `backups/`.

**Script 03: Vigilancia y triggers**

```bash
python scripts/03_vigilante_triggers.py
```

Supervisa el estado de las interfaces y los vecinos OSPF, aplica las acciones de recuperación previstas y registra los eventos en `logs/`.

**Integración de datos y API**

Los procesos de transformación XML a JSON y de comunicación con la API se documentarán con sus nombres y comandos definitivos cuando se incorporen los respectivos scripts a `scripts/`. Las pruebas de los métodos GET, POST y PUT se realizarán mediante Postman.

### 8. Seguridad

El proyecto aplica medidas de protección de secretos:

- Exclusión del archivo `.env` mediante `.gitignore`.
- Uso de variables de entorno para las credenciales.
- Separación entre secretos reales y plantilla de configuración.
- Protección de archivos temporales y entornos virtuales.
- Acceso remoto a los routers mediante SSH.

### 9. Autor

Proyecto académico: Automatización Multi-Regional RED-ANDINA TELECOM.