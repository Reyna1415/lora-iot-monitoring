# Nodo MSP430

[English](README.md) | **Español**

Firmware del nodo de sensores basado en la placa **MSP-EXP430FR6989**. Lee los sensores, envía las lecturas por LoRa al gateway cada 15 minutos y responde a los comandos que recibe.

## Sensores y funciones

- **LDR (luz):** entrada analógica, ADC de 12 bits.
- **Humedad de suelo:** entrada analógica, ADC de 12 bits.
- **BME280:** temperatura, humedad y presión, por I²C.
- **Nivel de agua:** entrada digital con pull-up interno.
- **LCD de la placa:** muestra temperatura, humedad o presión. Se cambia de pantalla con el botón S1.

## Conexiones

| Componente | Señal | Pin MSP430 |
|---|---|---|
| LoRa SX127x | MOSI | P2.0 (UCA0SIMO) |
| | MISO | P2.1 (UCA0SOMI) |
| | SCK | P2.2 (UCA0CLK) |
| | NSS (CS) | P2.3 |
| | DIO0 | P1.5 |
| BME280 | SDA | P1.6 |
| | SCL | P1.7 |
| LDR | Analógico | P9.2 (A10) |
| Humedad de suelo | Analógico | P9.3 (A11) |
| Nivel de agua | Digital | P1.4 |
| Botón de pantalla | S1 | P1.1 |

El BME280 usa la dirección I²C `0x76`. El SPI y el I²C trabajan a 100 kHz.

## Estructura

```
msp430_node/
├── main.c                 Lazo principal, comandos LoRa y pantalla LCD
├── include/               Encabezados (.h)
├── src/
│   ├── LoRa.c             SPI y manejo del SX127x (TX / RX)
│   ├── bme280.c           I²C y compensación del BME280
│   ├── analog_sensors.c   ADC (LDR y humedad de suelo)
│   ├── digital.c          Nivel de agua, botón, timer de 15 min y debounce
│   └── hal_LCD.c          Controlador del LCD de la placa
├── driverlib/             MSP430 DriverLib de TI
└── targetConfigs/         Configuración del depurador
```

## Compilar y programar

1. Instala **Code Composer Studio (CCS)**.
2. Importa el proyecto: *File → Import → Code Composer Studio → CCS Projects* y selecciona esta carpeta. El proyecto aparece como `Proyecto_IoT`.
3. Conecta la placa por USB.
4. Compila y programa con *Run → Debug* (F11).

## Funcionamiento

- **Reporte automático:** cada 15 minutos (timer A0 con ACLK) lee todos los sensores y envía un paquete tipo `0x00`. Después reinicia el microcontrolador.
- **Comandos:** cuando DIO0 avisa que llegó un paquete, lo lee y, si viene del gateway (`0x00`) para este nodo (`0x01`), ejecuta el comando del 0 al 6.
- **LCD:** el botón S1 recorre las pantallas temperatura → humedad → presión → apagada.

El formato de cada paquete está en el [README general](../README-es.md#protocolo-lora).
