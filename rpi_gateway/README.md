# Raspberry Pi Gateway

**English** | [Español](README-es.md)

Python program that runs on a **Raspberry Pi** with a **LoRa SX127x** module. It receives packets from the MSP430 and ESP8266 nodes, converts them to physical values, and sends them to the API. It also receives commands from the app over UDP and forwards them to the nodes via LoRa.

## Wiring

| LoRa pin (SX127x) | Raspberry Pi pin (physical) |
|---|---|
| VCC | 3.3 V (pin 1 or 17) |
| GND | GND (pin 6, 9, etc.) |
| SCK | Pin 23 (GPIO11) |
| MISO | Pin 21 (GPIO9) |
| MOSI | Pin 19 (GPIO10) |
| NSS (CS) | Pin 24 (GPIO8 / CE0) |
| RESET | Pin 22 (GPIO25) |
| DIO0 | Pin 7 (GPIO4) |

The LoRa module is powered with **3.3 V**. Do not connect it to 5 V.

## Requirements

1. Enable SPI: `sudo raspi-config` → *Interface Options* → *SPI*.
2. Install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

| Package | Used for |
|---|---|
| `httpx` | Sending readings to the API |
| `spidev` | SPI communication with the LoRa module |
| `gpiozero` | LoRa RESET pin |
| `lgpio` | Pin backend required by gpiozero 2.x (mandatory on Raspberry Pi 5) |
| `python-dotenv` | Loads the configuration from the `.env` file |

On Raspberry Pi OS you can also install them with `sudo apt install python3-spidev python3-gpiozero python3-lgpio python3-dotenv`. In that case, create the environment with `python3 -m venv --system-site-packages .venv`.

## Configuration

The API address is set in a `.env` file, not in the code.

1. Copy the template:

   ```bash
   cp .env.example .env
   ```

2. Open `.env` and set the API address:

   ```ini
   API_URL=http://192.168.1.50:8000/IoT_LoRa_Project
   ```

| Variable | Required | Description |
|---|---|---|
| `API_URL` | Yes | Base URL of the API: `http://`, IP or domain, port, and prefix, with no trailing `/` |

The `.env` file is listed in `.gitignore` and is not pushed to the repository; only `.env.example` is. If `API_URL` is missing, the program stops on startup with `KeyError: 'API_URL'`.

## Run

```bash
python3 main.py
```

## How It Works

- **LoRa reception:** listens in continuous RX mode. It discards packets with a CRC error and processes those addressed to the gateway (`0x00`).
- **Sending to the API:**
  - Automatic reports (MSP `0x00` and ESP `0x0F`): `POST /IoT_LoRa_Project/readings`, stored in the history.
  - On-demand readings: `POST /IoT_LoRa_Project/readings/current`, only update the current value.
- **Offline backup:** if an automatic report cannot be sent, it is saved in `local_buffer.db` (SQLite). It is resent, with its original timestamp, the next time a send succeeds.
- **Commands:** listens on **UDP port 5005**. It receives the command number as text (for example `"3"`) and sends it to the matching node: 0 to both, 1 to 6 to the MSP430, and 7 to 13 to the ESP8266.

### Value Conversion

| Sensor | Conversion |
|---|---|
| LDR | `value × 100 / 4095` → % |
| Soil moisture | Linear calibration: 3500 = dry (0 %), 1000 = wet (100 %) |
| BME280 temperature | `value / 100` → °C |
| BME280 humidity | `value / 1024` → %RH |
| BME280 pressure | `value / 256 / 100` → hPa |
| DS18B20 temperature | `float` as is → °C |

The full protocol is described in the [general README](../README.md#lora-protocol).
