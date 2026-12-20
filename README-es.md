# Proyecto de monitoreo IoT LoRa

[English](README.md) | **Español**

Sistema de monitoreo con dos nodos de sensores que se comunican por radio LoRa (434 MHz) con un gateway en una Raspberry Pi. El gateway guarda las lecturas en una base de datos PostgreSQL a través de una API REST, y una app de escritorio muestra los datos y envía comandos a los nodos.

## Arquitectura

![Diagrama de bloques del proyecto de monitoreo IoT LoRa](docs/iot-lora-block-diagram.drawio.svg)

## Estructura del repositorio

```text
iot-lora-project/
├── README.md
├── README-es.md
├── docs/              Diagrama de bloques (.drawio.svg y .drawio.png)
├── msp430_node/       Firmware del nodo 1 (MSP430FR6989)
├── esp8266_node/      Firmware del nodo 2 (NodeMCU ESP8266)
├── rpi_gateway/       Gateway LoRa en la Raspberry Pi
├── iot_lora_api/      API REST y conexión a PostgreSQL
└── iot_lora_app/      App de escritorio (dashboard y tablas)
```

| Carpeta | Qué es | Tecnología |
|---|---|---|
| [msp430_node](msp430_node/) | Nodo 1: LDR, humedad de suelo, BME280 (temperatura, humedad y presión), nivel de agua y LCD | C, Code Composer Studio |
| [esp8266_node](esp8266_node/) | Nodo 2: temperatura DS18B20 y dos relays | C++ (Arduino), PlatformIO |
| [rpi_gateway](rpi_gateway/) | Recibe por LoRa, envía a la API y reenvía comandos a los nodos | Python |
| [iot_lora_api](iot_lora_api/) | API REST que guarda y consulta las lecturas en PostgreSQL | Python, FastAPI |
| [iot_lora_app](iot_lora_app/) | Dashboard y tablas de lecturas; envía comandos al gateway | Python, Flet |

Cada carpeta tiene su propio README con los detalles de instalación y uso.

## Protocolo LoRa

Todos los equipos usan la misma configuración de radio: **434 MHz, BW 125 kHz, SF7, CR 4/5**.

Cada paquete empieza con 3 bytes de cabecera:

| Byte | Contenido |
|---|---|
| 0 | Origen |
| 1 | Destino |
| 2 | Tipo de paquete o comando |

**Direcciones:**

| Dirección | Equipo |
|---|---|
| `0x00` | Raspberry Pi (gateway) |
| `0x01` | MSP430 |
| `0x02` | ESP8266 |

**Comandos (gateway → nodo):**

| Comando | Destino | Acción |
|---|---|---|
| 0 | MSP430 y ESP8266 | Leer y enviar todo |
| 1 | MSP430 | LDR |
| 2 | MSP430 | Humedad de suelo |
| 3 | MSP430 | Temperatura BME280 |
| 4 | MSP430 | Humedad BME280 |
| 5 | MSP430 | Presión BME280 |
| 6 | MSP430 | Nivel de agua |
| 7 | ESP8266 | Temperatura DS18B20 |
| 8 / 9 | ESP8266 | Relay 1 encender / apagar |
| 10 / 11 | ESP8266 | Relay 2 encender / apagar |

**Respuestas (nodo → gateway):**

| Tipo | Origen | Contenido | Tamaño |
|---|---|---|---|
| `0x00` | MSP430 | Reporte automático completo (cada 15 min) | 20 bytes |
| `0x01` | MSP430 | Reporte completo por comando | 20 bytes |
| `0x02` | MSP430 | LDR (`uint16`, ADC 12 bits) | 5 bytes |
| `0x03` | MSP430 | Humedad de suelo (`uint16`, ADC 12 bits) | 5 bytes |
| `0x04` | MSP430 | Temperatura (`int32`, °C × 100) | 7 bytes |
| `0x05` | MSP430 | Humedad (`uint32`, %RH × 1024) | 7 bytes |
| `0x06` | MSP430 | Presión (`uint32`, Pa × 256) | 7 bytes |
| `0x07` | MSP430 | Nivel de agua (1 byte) | 4 bytes |
| `0x08` | ESP8266 | Temperatura DS18B20 por comando (`float`) | 7 bytes |
| `0x0F` | ESP8266 | Temperatura DS18B20 automática (`float`, cada 15 min) | 7 bytes |

Los valores enteros del MSP430 van en big-endian. El `float` del ESP8266 va en little-endian.

## IDs de sensores en la base de datos

| ID | Sensor |
|---|---|
| 0 | Humedad de suelo |
| 1 | Temperatura BME280 |
| 2 | Humedad BME280 |
| 3 | Presión BME280 |
| 4 | Nivel de agua |
| 5 | LDR (luz) |
| 6 | Temperatura DS18B20 |

## Puesta en marcha

1. **Base de datos y API:** configura PostgreSQL y arranca la API ([iot_lora_api](iot_lora_api/README-es.md)).
2. **Gateway:** conecta el módulo LoRa a la Raspberry Pi y ejecuta el gateway ([rpi_gateway](rpi_gateway/README-es.md)).
3. **Nodos:** programa el MSP430 ([msp430_node](msp430_node/README-es.md)) y el ESP8266 ([esp8266_node](esp8266_node/README-es.md)).
4. **App:** ejecuta el dashboard ([iot_lora_app](iot_lora_app/README-es.md)).

La configuración (direcciones y credenciales) va en un archivo `.env` en cada carpeta de Python, nunca en el código. Cada carpeta incluye una plantilla `.env.example`: cópiala como `.env` y complétala.

| Carpeta | Variables |
|---|---|
| [iot_lora_api](iot_lora_api/README-es.md#configuración) | `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_PORT` |
| [rpi_gateway](rpi_gateway/README-es.md#configuración) | `API_URL` |
| [iot_lora_app](iot_lora_app/README-es.md#configuración) | `API_URL`, `RPI_IP` |

Los archivos `.env` están en `.gitignore` y no se suben al repositorio.
