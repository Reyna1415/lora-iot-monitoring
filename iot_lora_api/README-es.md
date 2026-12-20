# API IoT LoRa

[English](README.md) | **Español**

API REST hecha con **FastAPI** que guarda las lecturas de los sensores en **PostgreSQL** y las entrega a la app. El gateway escribe en ella y la app consulta.

## Requisitos

- Python 3.10 o más reciente
- Una base de datos PostgreSQL con las tablas, procedimientos y funciones del proyecto

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

La API usa estos procedimientos y funciones de la base de datos. Su definición (el script SQL) **no está incluida** en este repositorio:

| Tipo | Nombre |
|---|---|
| Procedimiento | `add_reading(id, value, timestamp)` |
| Procedimiento | `add_reading_current(id, value)` |
| Función | `get_sensor_info(sensor_id)` |
| Función | `get_last_reading(sensor_id)` |
| Función | `get_last_reading_table(sensor_id)` |
| Función | `get_readings_by_dates(sensor_id, start, end)` |
| Función | `get_readings_avg_by_dates(sensor_id, start, end)` |
| Función | `get_all_readings_by_dates(start, end)` |

## Configuración

La conexión a la base de datos se configura con variables de entorno. Nunca escribas las credenciales en el código.

| Variable | Obligatoria | Descripción |
|---|---|---|
| `DB_HOST` | Sí | Servidor de PostgreSQL |
| `DB_USER` | Sí | Usuario |
| `DB_PASSWORD` | Sí | Contraseña |
| `DB_NAME` | No | Nombre de la base de datos (por defecto `IoT_LoRa_project`) |
| `DB_PORT` | No | Puerto (por defecto `5432`) |

### En tu computadora: archivo `.env`

1. Copia la plantilla:

   ```bash
   # Windows
   copy .env.example .env
   # Linux / macOS
   cp .env.example .env
   ```

2. Abre `.env` y completa tus datos:

   ```ini
   DB_HOST=localhost
   DB_NAME=IoT_LoRa_project
   DB_USER=mi_usuario
   DB_PASSWORD=mi_contraseña
   DB_PORT=5432
   ```

`db.py` carga este archivo automáticamente con `python-dotenv` al iniciar la API. El archivo `.env` está en `.gitignore` y **no se sube** al repositorio. Solo se sube `.env.example`, que no tiene datos reales.

Si falta una variable obligatoria, la API muestra en la consola `Falta la variable de entorno 'DB_...'` y no se conecta a la base de datos.

### En el servidor: variables del sistema

`load_dotenv()` no reemplaza las variables que ya existen en el sistema. En el servidor puedes definirlas sin usar un `.env` dentro del proyecto, por ejemplo en el servicio de systemd que ejecuta la API:

```ini
[Service]
EnvironmentFile=/ruta/segura/iot-api.env
ExecStart=/ruta/a/.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
```

## Ejecutar

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

La documentación interactiva queda en `http://<servidor>:8000/docs`.

Si la API corre en un puerto distinto de 80, inclúyelo en `API_URL` del `.env` del gateway y de la app (por ejemplo `API_URL=http://192.168.1.50:8000/IoT_LoRa_Project`).

## Endpoints

Todas las rutas usan el prefijo `/IoT_LoRa_Project`.

| Método | Ruta | Parámetros | Descripción |
|---|---|---|---|
| POST | `/readings` | JSON `{id, value, timestamp?}` | Guarda una lectura en el histórico |
| POST | `/readings/current` | JSON `{id, value}` | Actualiza el valor actual de un sensor |
| GET | `/readings/sensor_info` | `sensorID` | Nombre, modelo, zona y unidad del sensor |
| GET | `/readings/last_reading` | `sensorID` | Última lectura del sensor |
| GET | `/readings/last_reading_table` | `sensorID` | Última lectura registrada en el histórico |
| GET | `/readings/readings_by_date` | `sensorID`, `start`, `end` | Lecturas de un sensor en un rango de fechas |
| GET | `/readings/all_readings_by_date` | `start`, `end` | Lecturas de todos los sensores en un rango de fechas |
| GET | `/readings/readings_avg_date` | `sensorID`, `start`, `end` | Promedios de un sensor en un rango de fechas |

Las fechas van en formato ISO 8601, por ejemplo `2026-01-15T00:00:00`. Los IDs de los sensores están en el [README general](../README-es.md#ids-de-sensores-en-la-base-de-datos).

## Estructura

```
iot_lora_api/
├── main.py              Crea la app FastAPI y registra las rutas
├── db.py                Conexión a PostgreSQL (lee las variables de entorno)
├── .env.example         Plantilla de variables de entorno (sin datos reales)
├── models/readings.py   Modelos Pydantic de entrada y salida
├── routes/readings.py   Endpoints
└── crud/readings.py     Consultas a la base de datos
```
