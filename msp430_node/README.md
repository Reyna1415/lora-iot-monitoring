# MSP430 Node

**English** | [Español](README-es.md)

Firmware for the sensor node based on the **MSP-EXP430FR6989** board. It reads the sensors, sends the readings to the gateway via LoRa every 15 minutes, and responds to the commands it receives.

## Sensors and Features

- **LDR (light):** analog input, 12-bit ADC.
- **Soil moisture:** analog input, 12-bit ADC.
- **BME280:** temperature, humidity, and pressure over I²C.
- **Water level:** digital input with internal pull-up.
- **On-board LCD:** shows temperature, humidity, or pressure. Button S1 switches the screen.

## Wiring

| Component | Signal | MSP430 Pin |
|---|---|---|
| LoRa SX127x | MOSI | P2.0 (UCA0SIMO) |
| | MISO | P2.1 (UCA0SOMI) |
| | SCK | P2.2 (UCA0CLK) |
| | NSS (CS) | P2.3 |
| | DIO0 | P1.5 |
| BME280 | SDA | P1.6 |
| | SCL | P1.7 |
| LDR | Analog | P9.2 (A10) |
| Soil moisture | Analog | P9.3 (A11) |
| Water level | Digital | P1.4 |
| Screen button | S1 | P1.1 |

The BME280 uses I²C address `0x76`. SPI and I²C run at 100 kHz.

## Structure

```
msp430_node/
├── main.c                 Main loop, LoRa commands, and LCD screen
├── include/               Headers (.h)
├── src/
│   ├── LoRa.c             SPI and SX127x handling (TX / RX)
│   ├── bme280.c           I²C and BME280 compensation
│   ├── analog_sensors.c   ADC (LDR and soil moisture)
│   ├── digital.c          Water level, button, 15-min timer, and debounce
│   └── hal_LCD.c          On-board LCD driver
├── driverlib/             TI MSP430 DriverLib
└── targetConfigs/         Debugger configuration
```

## Build and Flash

1. Install **Code Composer Studio (CCS)**.
2. Import the project: *File → Import → Code Composer Studio → CCS Projects* and select this folder. The project appears as `Proyecto_IoT`.
3. Connect the board via USB.
4. Build and flash with *Run → Debug* (F11).

## How It Works

- **Automatic report:** every 15 minutes (timer A0 with ACLK) it reads all sensors and sends a type `0x00` packet. Then it resets the microcontroller.
- **Commands:** when DIO0 signals that a packet arrived, it reads it and, if it comes from the gateway (`0x00`) for this node (`0x01`), runs command 0 to 6.
- **LCD:** button S1 cycles through the screens temperature → humidity → pressure → off.

The format of each packet is described in the [general README](../README.md#lora-protocol).
