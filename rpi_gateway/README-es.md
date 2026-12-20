# Gateway Raspberry Pi

[English](README.md) | **Español**

Programa en Python que corre en una **Raspberry Pi** con un módulo **LoRa SX127x**. Recibe los paquetes de los nodos MSP430 y ESP8266, los convierte a valores físicos y los envía a la API. También recibe comandos por UDP desde la app y los reenvía a los nodos por LoRa.

## Conexiones

| Pin LoRa (SX127x) | Pin Raspberry Pi (físico) |
|---|---|
| VCC | 3.3 V (pin 1 o 17) |
| GND | GND (pin 6, 9, etc.) |
| SCK | Pin 23 (GPIO11) |
| MISO | Pin 21 (GPIO9) |
| MOSI | Pin 19 (GPIO10) |
| NSS (CS) | Pin 24 (GPIO8 / CE0) |
| RESET | Pin 22 (GPIO25) |
| DIO0 | Pin 7 (GPIO4) |

El módulo LoRa se alimenta con **3.3 V**. No lo conectes a 5 V.

## Requisitos

1. Activa SPI: `sudo raspi-config` → *Interface Options* → *SPI*.
2. Instala las dependencias:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

| Paquete | Para qué se usa |
|---|---|
| `httpx` | Enviar las lecturas a la API |
| `spidev` | Comunicación SPI con el módulo LoRa |
| `gpiozero` | Pin RESET del LoRa |
| `lgpio` | Backend de pines que necesita gpiozero 2.x (obligatorio en Raspberry Pi 5) |
| `python-dotenv` | Carga la configuración desde el archivo `.env` |

En Raspberry Pi OS también puedes instalarlos con `sudo apt install python3-spidev python3-gpiozero python3-lgpio python3-dotenv`. En ese caso crea el entorno con `python3 -m venv --system-site-packages .venv`.

## Configuración

La dirección de la API se define en un archivo `.env`, no en el código.

1. Copia la plantilla:

   ```bash
   cp .env.example .env
   ```

2. Abre `.env` y escribe la dirección de la API:

   ```ini
   API_URL=http://192.168.1.50:8000/IoT_LoRa_Project
   ```

| Variable | Obligatoria | Descripción |
|---|---|---|
| `API_URL` | Sí | URL base de la API: `http://`, IP o dominio, puerto y prefijo, sin `/` al final |

El archivo `.env` está en `.gitignore` y no se sube al repositorio; solo se sube `.env.example`. Si falta `API_URL`, el programa se detiene al iniciar con `KeyError: 'API_URL'`.

## Ejecutar

```bash
python3 main.py
```

## Funcionamiento

- **Recepción LoRa:** escucha en modo RX continuo. Descarta los paquetes con error de CRC y procesa los que van dirigidos al gateway (`0x00`).
- **Envío a la API:**
  - Reportes automáticos (MSP `0x00` y ESP `0x0F`): `POST /IoT_LoRa_Project/readings`, se guardan en el histórico.
  - Lecturas por comando: `POST /IoT_LoRa_Project/readings/current`, solo actualizan el valor actual.
- **Respaldo sin conexión:** si un reporte automático no se puede enviar, se guarda en `local_buffer.db` (SQLite). Se reenvía, con su hora original, la próxima vez que un envío funcione.
- **Comandos:** escucha en el **puerto UDP 5005**. Recibe el número de comando como texto (por ejemplo `"3"`) y lo envía al nodo que corresponde: 0 a ambos, 1 a 6 al MSP430, y 7 a 13 al ESP8266.

### Conversión de valores

| Sensor | Conversión |
|---|---|
| LDR | `valor × 100 / 4095` → % |
| Humedad de suelo | Calibración lineal: 3500 = seco (0 %), 1000 = húmedo (100 %) |
| Temperatura BME280 | `valor / 100` → °C |
| Humedad BME280 | `valor / 1024` → %RH |
| Presión BME280 | `valor / 256 / 100` → hPa |
| Temperatura DS18B20 | `float` directo → °C |

El protocolo completo está en el [README general](../README-es.md#protocolo-lora).
