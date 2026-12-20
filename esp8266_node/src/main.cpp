// ----------- CONFIGURACIÓN DE PINES -----------
// -------------------- LORA --------------------
// Pin LoRa (SX127x)       Pin ESP8266 (Físico)
// SCK                     D5 (GPIO 14)
// MISO                    D6 (GPIO12)
// MOSI                    D7 (GPIO13)
// NSS (CS)                D8 (GPIO15)
// RESET                   D0 (GPIO16)
// DIO0                    D2 (GPIO4)

// ------------------- DS18B20 ------------------
// DS18B20                 D4 (GPIO2)

// ----------------- MODULO RELAY ---------------
// IN1                     D1 (GPIO5)
// IN2                     1  (TX)
// IN3                     3  (RX)

#include <Arduino.h>
#include <SPI.h>
#include <LoRa.h>
#include <OneWire.h>

// LoRa
#define SS    D8
#define RST   D0
#define DIO0  D2

// DS18B20
#define _INIT_CONV 0x44     // Comando para iniciar conversión de temperatura
#define _LEC_DS18B20 0xBE   // Comando para leer el contenido de notas
OneWire  DS18B20(D4);       
byte DS18B20_ADDR[8];
float TEMPERATURE;

// RELAY
#define RELAY_1 D1
#define RELAY_2 3
//#define RELAY_3 D3

// Temporizador (15 minutos = 900,000 milisegundos)
unsigned long LAST_REPORT = 0;
const unsigned long TIME_TO_SEND = 15 * 60 * 1000;


// -------------------- FUNCIONES --------------------
void LORA_INIT(void);
void RELAYS_INIT(void);
void DS18B20_INIT(void);
float READ_DS18B20(void);
void RELAYS(void);
void AUTO_REPORT();
void enviarConfirmacion(byte tipoConfirmacion);
void WRITE_TEMP();
void PROCESS_COMMAND(byte cmd);

// -------------------- SETUP --------------------
void setup() { 
  LORA_INIT();
  DS18B20_INIT();
  RELAYS_INIT();
  LAST_REPORT = millis();
}

// -------------------- LOOP --------------------
void loop() {
  int PACKET_SIZE = LoRa.parsePacket();
  if (PACKET_SIZE >= 3) { 
    byte ORIGIN = LoRa.read();
    byte DESTINATION = LoRa.read();
    byte COMMAND = LoRa.read();

    if (DESTINATION == 0x02 && ORIGIN == 0x00) {
      PROCESS_COMMAND(COMMAND);
    }
  }

  unsigned long ACTUAL_TIME = millis();
  if (ACTUAL_TIME - LAST_REPORT >= TIME_TO_SEND) {
    LAST_REPORT = ACTUAL_TIME;
    AUTO_REPORT();
  }

}

// -------------------- INICIALIZACIÓN LORA --------------------
void LORA_INIT(void){
  LoRa.setPins(SS, RST, DIO0);
  
  if (!LoRa.begin(434E6)) {   
   
    while (1);
  }

}

// -------------------- INICIALIZACIÓN DS18B20 --------------------
void DS18B20_INIT(void){
  if (!DS18B20.search(DS18B20_ADDR)) {
    DS18B20.reset_search();
    delay(250);
  }
}

// -------------------- INICIALIZACIÓN RELAYS --------------------
void RELAYS_INIT(void){
  pinMode(RELAY_1, OUTPUT);
  pinMode(RELAY_2, OUTPUT);
  //pinMode(RELAY_3, OUTPUT);
  
  digitalWrite(RELAY_1, HIGH);
  digitalWrite(RELAY_2, HIGH);
  //digitalWrite(RELAY_3, HIGH);
}
  
// -------------------- DS18B20 --------------------
float READ_DS18B20(void){ 
  // Inicia lectura
  DS18B20.reset();
  DS18B20.select(DS18B20_ADDR);
  DS18B20.write(_INIT_CONV);
  delay(750);

  // Lee resultado
  DS18B20.reset();
  DS18B20.select(DS18B20_ADDR);
  DS18B20.write(_LEC_DS18B20);
  
  int16_t RAW_TEMP = DS18B20.read();  // LSB
  RAW_TEMP |= (DS18B20.read() << 8);  // MSB
  
  TEMPERATURE = (float)RAW_TEMP / 16.0;
  return TEMPERATURE;
}

// -------------------- PROCESAMIENTO DE COMANDOS --------------------
void PROCESS_COMMAND(byte cmd) {
  switch (cmd) {
    case 0: // Enviar todo
      WRITE_TEMP();
      break;
    
      case 7: // Leer Temperatura por petición
      WRITE_TEMP();
      break;

    case 8: // Relay 1 ON
      digitalWrite(RELAY_1, LOW); 
      break;

    case 9: // Relay 1 OFF
      digitalWrite(RELAY_1, HIGH);
      break;

    case 10: // Relay 2 ON
      digitalWrite(RELAY_2, LOW); 
      break;

    case 11: // Relay 2 OFF
      digitalWrite(RELAY_2, HIGH);
      break;
    
    //case 12: // Relay 3 ON
    //  digitalWrite(RELAY_3, LOW); 
    //  break;

    //case 13: // Relay 3 OFF
    //  digitalWrite(RELAY_3, HIGH);
    //  break;

    default:
      break;
  }
}

// -------------------- ENVÍO DE DATOS --------------------
void WRITE_TEMP() {
  float temp = READ_DS18B20();
  LoRa.beginPacket();
  LoRa.write(0x02); // Origen
  LoRa.write(0x00); // Destino (Pi)
  LoRa.write(0x08); // Tipo de reporte (Temperatura ESP)
  byte *p = (byte *)&temp;
  LoRa.write(p, 4);
  LoRa.endPacket();
} 

// --- ENVÍO AUTOMÁTICO (ID de comando 0x0F) ---
void AUTO_REPORT() {
  float temp = READ_DS18B20();
  
  LoRa.beginPacket();
  LoRa.write(0x02); // Origen
  LoRa.write(0x00); // Destino 
  LoRa.write(0x0F); // Tipo de reporte: 0x0F (Reporte Automático ESP)
  
  byte *p = (byte *)&temp;
  LoRa.write(p, 4);
  LoRa.endPacket();
}