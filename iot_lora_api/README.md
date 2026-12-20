# LoRa IoT API

**English** | [Español](README-es.md)

REST API built with **FastAPI** that stores sensor readings in **PostgreSQL** and serves them to the app. The gateway writes to it and the app reads from it.

## Requirements

- Python 3.10 or newer
- A PostgreSQL database with the project's tables, procedures, and functions

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

The API uses these database procedures and functions. Their definition (the SQL script) is **not included** in this repository:

| Type | Name |
|---|---|
| Procedure | `add_reading(id, value, timestamp)` |
| Procedure | `add_reading_current(id, value)` |
| Function | `get_sensor_info(sensor_id)` |
| Function | `get_last_reading(sensor_id)` |
| Function | `get_last_reading_table(sensor_id)` |
| Function | `get_readings_by_dates(sensor_id, start, end)` |
| Function | `get_readings_avg_by_dates(sensor_id, start, end)` |
| Function | `get_all_readings_by_dates(start, end)` |

## Configuration

The database connection is configured with environment variables. Never write credentials in the code.

| Variable | Required | Description |
|---|---|---|
| `DB_HOST` | Yes | PostgreSQL server |
| `DB_USER` | Yes | User |
| `DB_PASSWORD` | Yes | Password |
| `DB_NAME` | No | Database name (default `IoT_LoRa_project`) |
| `DB_PORT` | No | Port (default `5432`) |

### On your computer: `.env` file

1. Copy the template:

   ```bash
   # Windows
   copy .env.example .env
   # Linux / macOS
   cp .env.example .env
   ```

2. Open `.env` and fill in your values:

   ```ini
   DB_HOST=localhost
   DB_NAME=IoT_LoRa_project
   DB_USER=my_user
   DB_PASSWORD=my_password
   DB_PORT=5432
   ```

`db.py` loads this file automatically with `python-dotenv` when the API starts. The `.env` file is listed in `.gitignore` and is **not pushed** to the repository. Only `.env.example` is pushed, and it contains no real data.

If a required variable is missing, the API prints `Falta la variable de entorno 'DB_...'` ("missing environment variable") to the console and does not connect to the database.

### On the server: system variables

`load_dotenv()` does not override variables that already exist in the system. On the server you can define them without a `.env` file inside the project, for example in the systemd service that runs the API:

```ini
[Service]
EnvironmentFile=/secure/path/iot-api.env
ExecStart=/path/to/.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
```

## Run

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The interactive documentation is available at `http://<server>:8000/docs`.

If the API runs on a port other than 80, include it in `API_URL` in the gateway and app `.env` files (for example `API_URL=http://192.168.1.50:8000/IoT_LoRa_Project`).

## Endpoints

All routes use the `/IoT_LoRa_Project` prefix.

| Method | Route | Parameters | Description |
|---|---|---|---|
| POST | `/readings` | JSON `{id, value, timestamp?}` | Stores a reading in the history |
| POST | `/readings/current` | JSON `{id, value}` | Updates a sensor's current value |
| GET | `/readings/sensor_info` | `sensorID` | Sensor name, model, zone, and unit |
| GET | `/readings/last_reading` | `sensorID` | Latest reading of the sensor |
| GET | `/readings/last_reading_table` | `sensorID` | Latest reading stored in the history |
| GET | `/readings/readings_by_date` | `sensorID`, `start`, `end` | Readings of one sensor in a date range |
| GET | `/readings/all_readings_by_date` | `start`, `end` | Readings of all sensors in a date range |
| GET | `/readings/readings_avg_date` | `sensorID`, `start`, `end` | Averages of one sensor in a date range |

Dates use ISO 8601 format, for example `2026-01-15T00:00:00`. Sensor IDs are listed in the [general README](../README.md#sensor-ids-in-the-database).

## Structure

```
iot_lora_api/
├── main.py              Creates the FastAPI app and registers the routes
├── db.py                PostgreSQL connection (reads environment variables)
├── .env.example         Environment variable template (no real data)
├── models/readings.py   Pydantic input and output models
├── routes/readings.py   Endpoints
└── crud/readings.py     Database queries
```
