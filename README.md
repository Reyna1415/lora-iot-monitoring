# LoRa IoT Monitoring Project

**English** | [Español](README-es.md)

Monitoring system with two sensor nodes that communicate via LoRa radio (434 MHz) with a gateway running on a Raspberry Pi. The gateway stores readings in a PostgreSQL database through a REST API, and a desktop app displays the data and sends commands to the nodes.

## Architecture

![Block diagram of the LoRa IoT monitoring project](docs/iot-lora-block-diagram.drawio.svg)

## Repository Structure

```text
lora-iot-monitoring/
├── README.md
├── README-es.md
├── docs/              Block diagram (.drawio.svg and .drawio.png)
├── msp430_node/       Node 1 firmware (MSP430FR6989)
├── esp8266_node/      Node 2 firmware (NodeMCU ESP8266)
├── rpi_gateway/       LoRa gateway on the Raspberry Pi
├── iot_lora_api/      REST API and PostgreSQL connection
└── iot_lora_app/      Desktop app (dashboard and tables)
```

| Folder | What it is | Technology |
|---|---|---|
| [msp430_node](msp430_node/) | Node 1: LDR, soil moisture, BME280 (temperature, humidity, and pressure), water level, and LCD | C, Code Composer Studio |
| [esp8266_node](esp8266_node/) | Node 2: DS18B20 temperature and two relays | C++ (Arduino), PlatformIO |
| [rpi_gateway](rpi_gateway/) | Receives via LoRa, sends to the API, and forwards commands to the nodes | Python |
| [iot_lora_api](iot_lora_api/) | REST API that stores and queries readings in PostgreSQL | Python, FastAPI |
| [iot_lora_app](iot_lora_app/) | Dashboard and reading tables; sends commands to the gateway | Python, Flet |

Each folder has its own README with installation and usage details.

## LoRa Protocol

All devices use the same radio configuration: **434 MHz, BW 125 kHz, SF7, CR 4/5**.

Every packet starts with a 3-byte header:

| Byte | Content |
|---|---|
| 0 | Source |
| 1 | Destination |
| 2 | Packet type or command |

**Addresses:**

| Address | Device |
|---|---|
| `0x00` | Raspberry Pi (gateway) |
| `0x01` | MSP430 |
| `0x02` | ESP8266 |

**Commands (gateway → node):**

| Command | Destination | Action |
|---|---|---|
| 0 | MSP430 and ESP8266 | Read and send everything |
| 1 | MSP430 | LDR |
| 2 | MSP430 | Soil moisture |
| 3 | MSP430 | BME280 temperature |
| 4 | MSP430 | BME280 humidity |
| 5 | MSP430 | BME280 pressure |
| 6 | MSP430 | Water level |
| 7 | ESP8266 | DS18B20 temperature |
| 8 / 9 | ESP8266 | Relay 1 on / off |
| 10 / 11 | ESP8266 | Relay 2 on / off |

**Responses (node → gateway):**

| Type | Source | Content | Size |
|---|---|---|---|
| `0x00` | MSP430 | Full automatic report (every 15 min) | 20 bytes |
| `0x01` | MSP430 | Full report on command | 20 bytes |
| `0x02` | MSP430 | LDR (`uint16`, 12-bit ADC) | 5 bytes |
| `0x03` | MSP430 | Soil moisture (`uint16`, 12-bit ADC) | 5 bytes |
| `0x04` | MSP430 | Temperature (`int32`, °C × 100) | 7 bytes |
| `0x05` | MSP430 | Humidity (`uint32`, %RH × 1024) | 7 bytes |
| `0x06` | MSP430 | Pressure (`uint32`, Pa × 256) | 7 bytes |
| `0x07` | MSP430 | Water level (1 byte) | 4 bytes |
| `0x08` | ESP8266 | DS18B20 temperature on command (`float`) | 7 bytes |
| `0x0F` | ESP8266 | Automatic DS18B20 temperature (`float`, every 15 min) | 7 bytes |

MSP430 integer values are sent in big-endian. The ESP8266 `float` is sent in little-endian.

## Sensor IDs in the Database

| ID | Sensor |
|---|---|
| 0 | Soil moisture |
| 1 | BME280 temperature |
| 2 | BME280 humidity |
| 3 | BME280 pressure |
| 4 | Water level |
| 5 | LDR (light) |
| 6 | DS18B20 temperature |

## Getting Started

1. **Database and API:** configure PostgreSQL and start the API ([iot_lora_api](iot_lora_api/README.md)).
2. **Gateway:** connect the LoRa module to the Raspberry Pi and run the gateway ([rpi_gateway](rpi_gateway/README.md)).
3. **Nodes:** program the MSP430 ([msp430_node](msp430_node/README.md)) and the ESP8266 ([esp8266_node](esp8266_node/README.md)).
4. **App:** run the dashboard ([iot_lora_app](iot_lora_app/README.md)).

Configuration (addresses and credentials) goes in a `.env` file in each Python folder, never in the code. Each folder includes a `.env.example` template: copy it as `.env` and fill it in.

| Folder | Variables |
|---|---|
| [iot_lora_api](iot_lora_api/README.md#configuration) | `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_PORT` |
| [rpi_gateway](rpi_gateway/README.md#configuration) | `API_URL` |
| [iot_lora_app](iot_lora_app/README.md#configuration) | `API_URL`, `RPI_IP` |

`.env` files are listed in `.gitignore` and are not pushed to the repository.
