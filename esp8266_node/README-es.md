# Nodo ESP8266

[English](README.md) | **Español**

Firmware del nodo basado en **NodeMCU v2 (ESP8266)**. Mide temperatura con un DS18B20, la envía por LoRa al gateway cada 15 minutos y controla dos relays según los comandos que recibe.

## Conexiones

| Componente | Señal | Pin NodeMCU |
|---|---|---|
| LoRa SX127x | SCK | D5 (GPIO14) |
| | MISO | D6 (GPIO12) |
| | MOSI | D7 (GPIO13) |
| | NSS (CS) | D8 (GPIO15) |
| | RESET | D0 (GPIO16) |
| | DIO0 | D2 (GPIO4) |
| DS18B20 | Datos | D4 (GPIO2), con resistencia pull-up de 4.7 kΩ |
| Módulo de relays | IN1 | D1 (GPIO5) |
| | IN2 | GPIO3 (RX) |

Los relays son activos en bajo: `LOW` los enciende y `HIGH` los apaga. Al arrancar quedan apagados.

Como el relay 2 usa el pin RX, no se puede usar el monitor serie mientras está conectado.

## Requisitos

- **VS Code** con la extensión **PlatformIO IDE**. La carpeta `.vscode/extensions.json` la recomienda al abrir el proyecto.

Las librerías se descargan solas al compilar (definidas en `platformio.ini`):

- `sandeepmistry/LoRa` ^0.8.0
- `paulstoffregen/OneWire` ^2.3.7

## Compilar y programar

1. Abre esta carpeta en VS Code.
2. Conecta el NodeMCU por USB.
3. En la barra de PlatformIO, usa **Build** y luego **Upload**.

Desde la terminal:

```bash
pio run              # compilar
pio run -t upload    # programar
```

## Comandos que atiende

| Comando | Acción | Respuesta |
|---|---|---|
| 0 | Leer todo | Paquete tipo `0x08` con la temperatura |
| 7 | Leer temperatura | Paquete tipo `0x08` con la temperatura |
| 8 / 9 | Relay 1 encender / apagar | Ninguna |
| 10 / 11 | Relay 2 encender / apagar | Ninguna |

Cada 15 minutos envía un paquete tipo `0x0F` con la temperatura. El formato está en el [README general](../README-es.md#protocolo-lora).
