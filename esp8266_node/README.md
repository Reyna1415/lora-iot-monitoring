# ESP8266 Node

**English** | [Español](README-es.md)

Firmware for the node based on **NodeMCU v2 (ESP8266)**. It measures temperature with a DS18B20, sends it to the gateway via LoRa every 15 minutes, and controls two relays based on the commands it receives.

## Wiring

| Component | Signal | NodeMCU Pin |
|---|---|---|
| LoRa SX127x | SCK | D5 (GPIO14) |
| | MISO | D6 (GPIO12) |
| | MOSI | D7 (GPIO13) |
| | NSS (CS) | D8 (GPIO15) |
| | RESET | D0 (GPIO16) |
| | DIO0 | D2 (GPIO4) |
| DS18B20 | Data | D4 (GPIO2), with a 4.7 kΩ pull-up resistor |
| Relay module | IN1 | D1 (GPIO5) |
| | IN2 | GPIO3 (RX) |

The relays are active-low: `LOW` turns them on and `HIGH` turns them off. On startup, they remain off.

Since relay 2 uses the RX pin, the serial monitor cannot be used while it is connected.

## Requirements

- **VS Code** with the **PlatformIO IDE** extension. The `.vscode/extensions.json` folder recommends it when opening the project.

The libraries are downloaded automatically when building (defined in `platformio.ini`):

- `sandeepmistry/LoRa` ^0.8.0
- `paulstoffregen/OneWire` ^2.3.7

## Build and Upload

1. Open this folder in VS Code.
2. Connect the NodeMCU via USB.
3. In the PlatformIO toolbar, click **Build** and then **Upload**.

From the terminal:

```bash
pio run              # build
pio run -t upload    # upload
```

## Supported Commands

| Command | Action | Response |
|---|---|---|
| 0 | Read all | Packet type `0x08` with the temperature |
| 7 | Read temperature | Packet type `0x08` with the temperature |
| 8 / 9 | Turn Relay 1 ON/OFF | None |
| 10 / 11 | Turn Relay 2 ON/OFF | None |

Every 15 minutes it sends a type `0x0F` packet with the temperature. The format is described in the [general README](../README.md#LoRa-protocol).
