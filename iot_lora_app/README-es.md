# App IoT LoRa

[English](README.md) | **Español**

App de escritorio hecha con **Flet** para ver las lecturas de los sensores y enviar comandos a los nodos. Consulta los datos en la API y envía los comandos al gateway por UDP.

## Pantallas

- **Dashboard:** tarjetas con la última lectura de cada sensor.
  - Al tocar una tarjeta se pide una lectura nueva de ese sensor.
  - El botón de actualizar pide todas las lecturas.
  - Dos interruptores encienden y apagan los relays del ESP8266.
- **Tablas:** lecturas de todos los sensores en un rango de fechas.

En el menú lateral se puede cambiar entre tema claro y oscuro, y el color de la app. La preferencia se guarda entre sesiones.

## Requisitos

- Python 3.12 o más reciente (`modules/table.py` usa comillas dobles anidadas en f-strings)

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

| Paquete | Para qué se usa |
|---|---|
| `flet` | Interfaz gráfica |
| `httpx` | Consultas a la API |
| `python-dotenv` | Carga la configuración desde el archivo `.env` |

## Configuración

Las direcciones se definen en un archivo `.env`, no en el código. `modules/config.py` las lee al iniciar.

1. Copia la plantilla:

   ```bash
   # Windows
   copy .env.example .env
   # Linux / macOS
   cp .env.example .env
   ```

2. Abre `.env` y completa las direcciones:

   ```ini
   API_URL=http://192.168.1.50:8000/IoT_LoRa_Project
   RPI_IP=192.168.1.60
   ```

| Variable | Obligatoria | Descripción |
|---|---|---|
| `API_URL` | Sí | URL base de la API: `http://`, IP o dominio, puerto y prefijo, sin `/` al final |
| `RPI_IP` | Sí | IP de la Raspberry Pi del gateway |

El archivo `.env` está en `.gitignore` y no se sube al repositorio; solo se sube `.env.example`. Si falta una variable, la app se detiene al iniciar con `KeyError`.

La computadora donde corre la app debe poder llegar a la Raspberry Pi por el **puerto UDP 5005** (`RPI_UDP_PORT` en `modules/config.py`).

## Ejecutar

```bash
python main.py
```

También puedes usar `flet run`.

## Comandos que envía

| Acción en la app | Comando UDP |
|---|---|
| Botón de actualizar | 0 |
| Tarjeta LDR | 1 |
| Tarjeta humedad de suelo | 2 |
| Tarjeta temperatura BME280 | 3 |
| Tarjeta humedad BME280 | 4 |
| Tarjeta presión BME280 | 5 |
| Tarjeta nivel de agua | 6 |
| Tarjeta temperatura DS18B20 | 7 |
| Relay 1 encender / apagar | 8 / 9 |
| Relay 2 encender / apagar | 10 / 11 |

## Estructura

```
iot_lora_app/
├── main.py               App principal, navegación y tema
├── .env.example          Plantilla de variables de entorno (sin datos reales)
├── modules/
│   ├── config.py         Lee API_URL y RPI_IP desde .env
│   ├── dashboard.py      Lógica del dashboard y envío de comandos
│   ├── table.py          Lógica de la tabla por fechas
│   └── functions.py      Componentes reutilizables (tarjetas, campos y tablas)
└── ui/
    ├── ui_dashboard.py   Diseño del dashboard
    └── ui_table.py       Diseño de la tabla
```
