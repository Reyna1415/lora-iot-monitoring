# LoRa IoT App

**English** | [Español](README-es.md)

Desktop app built with **Flet** to view sensor readings and send commands to the nodes. It reads data from the API and sends commands to the gateway over UDP.

## Screens

- **Dashboard:** cards with the latest reading of each sensor.
  - Tapping a card requests a new reading from that sensor.
  - The refresh button requests all readings.
  - Two switches turn the ESP8266 relays on and off.
- **Tables:** readings of all sensors in a date range.

From the side menu you can switch between light and dark theme and change the app color. The preference is saved between sessions.

## Requirements

- Python 3.12 or newer (`modules/table.py` uses nested double quotes inside f-strings)

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

| Package | Used for |
|---|---|
| `flet` | User interface |
| `httpx` | API requests |
| `python-dotenv` | Loads the configuration from the `.env` file |

## Configuration

The addresses are set in a `.env` file, not in the code. `modules/config.py` reads them on startup.

1. Copy the template:

   ```bash
   # Windows
   copy .env.example .env
   # Linux / macOS
   cp .env.example .env
   ```

2. Open `.env` and fill in the addresses:

   ```ini
   API_URL=http://192.168.1.50:8000/IoT_LoRa_Project
   RPI_IP=192.168.1.60
   ```

| Variable | Required | Description |
|---|---|---|
| `API_URL` | Yes | Base URL of the API: `http://`, IP or domain, port, and prefix, with no trailing `/` |
| `RPI_IP` | Yes | IP of the gateway's Raspberry Pi |

The `.env` file is listed in `.gitignore` and is not pushed to the repository; only `.env.example` is. If a variable is missing, the app stops on startup with `KeyError`.

The computer running the app must be able to reach the Raspberry Pi on **UDP port 5005** (`RPI_UDP_PORT` in `modules/config.py`).

## Run

```bash
python main.py
```

You can also use `flet run`.

## Commands Sent

| Action in the app | UDP command |
|---|---|
| Refresh button | 0 |
| LDR card | 1 |
| Soil moisture card | 2 |
| BME280 temperature card | 3 |
| BME280 humidity card | 4 |
| BME280 pressure card | 5 |
| Water level card | 6 |
| DS18B20 temperature card | 7 |
| Relay 1 on / off | 8 / 9 |
| Relay 2 on / off | 10 / 11 |

## Structure

```
iot_lora_app/
├── main.py               Main app, navigation, and theme
├── .env.example          Environment variable template (no real data)
├── modules/
│   ├── config.py         Reads API_URL and RPI_IP from .env
│   ├── dashboard.py      Dashboard logic and command sending
│   ├── table.py          Date-range table logic
│   └── functions.py      Reusable components (cards, fields, and tables)
└── ui/
    ├── ui_dashboard.py   Dashboard layout
    └── ui_table.py       Table layout
```
