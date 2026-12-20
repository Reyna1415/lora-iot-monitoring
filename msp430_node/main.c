// ******************** LIBRERÍAS ********************
#include <msp430.h> 
#include <stdint.h>
#include <string.h>
#include <stdbool.h>
#include "analog_sensors.h"
#include "bme280.h"
#include "digital.h"
#include "LoRa.h"
#include "hal_LCD.h"

// ******************** FUNCIONES ********************
float VALUE_TO_SHOW(uint8_t OPTION, uint32_t RAW_VALUE);
void PROCESS_LORA_COMMAND(uint8_t COMMAND);
void READ_AND_SEND_ALL(bool type);
void CHANGE_SCREEN(void);
void displayStaticText(char *msg);


// ******************** VARIABLES ********************
bool WATER_LEVEL;
uint16_t LDR, SOIL_HUMIDITY;
int32_t TEMPERATURE;
uint32_t PRESSURE, HUMIDITY;
volatile uint8_t TIMER_READY = 0;
volatile uint8_t LORA_COMMAND_RECEIVED = 0;
volatile uint8_t REFRESH_LCD = 0;
volatile uint8_t LCD_ON_OFF = 0;   
volatile uint8_t SENSOR_INDEX = 3;  
volatile unsigned char mode = 0; // Requerido por hal_LCD.c
uint8_t BUFFER[64]; 
int LENGHT;


// ******************** MAIN ********************
int main(void) {
    WDTCTL = WDTPW | WDTHOLD;   // Ingresa contraseña y deshabilita del WATCHDOG
    PM5CTL0 &= ~LOCKLPM5;       // Desbloquea pines I/O
    Init_LCD();
    ADC_INIT();                 // Inicializa el ADC
    DIGITAL_SETUP();            // Inicializa parte digital
    I2C_INIT();                 // Inicializa I2C
    BME280_INIT();              // Inicializa sensor BME280
    READ_BME280_COMPENSATION_PARAMETERS(); 
    SPI_INIT();                 // Inicializa SPI
    LORA_INIT();                // Inicializa LORA
    TIMER_INIT();               // Inicialilza el timer
    __enable_interrupt(); 
    LCDCCTL0 &= ~LCDON;         // Apaga pantalla LCD
    while(1){
        // REPORTE AUTOMÁTICO (Cada 15 minuts)
        if (TIMER_READY){
            TIMER_READY = 0;
            READ_AND_SEND_ALL(true);
            WDTCTL = 0x00;  // Resetea todo
        }

        // COMANDO EXTERNO
        if (LORA_COMMAND_RECEIVED){
            LORA_COMMAND_RECEIVED = 0;
            LENGHT = LORA_RX(BUFFER);
            if (LENGHT >= 3) {
                if ((BUFFER[0] == 0x00) && (BUFFER[1] == 0x01)){
                    PROCESS_LORA_COMMAND(BUFFER[2]);
                }
            }
            WRITE_LORA(0x01, 0x85); 
        }
        
        if (REFRESH_LCD) {
            REFRESH_LCD = 0;
            CHANGE_SCREEN();
        }
    }
}

// ******************** LEE Y ENVÍA TODO ********************
void READ_AND_SEND_ALL (bool type) {
    LDR = ADC_READ(true); 
    SOIL_HUMIDITY = ADC_READ(false);     
    TEMPERATURE = BME280_SENSOR(0);
    HUMIDITY = BME280_SENSOR(1);
    PRESSURE = BME280_SENSOR(2);
    WATER_LEVEL = READ_DIGITAL();

    uint8_t DATA_OUT[20];           // 1+1+1+2+2+4+4+4+1 = 20
    DATA_OUT[0] = 0x01;             // Byte de dirección de origen
    DATA_OUT[1] = 0x00;             // Byte de dirección de destino
    if (type) DATA_OUT[2] = 0x00;   // Byte de tipo de reporte (15 minutos)
    else DATA_OUT[2] = 0x01;        // Byte de reporte (Por pedido)            
    // LDR
    DATA_OUT[3] = (LDR >> 8) & 0xFF; 
    DATA_OUT[4] = LDR & 0xFF;
    // SOIL HUMIDITY        
    DATA_OUT[5] = (SOIL_HUMIDITY >> 8) & 0xFF;
    DATA_OUT[6] = SOIL_HUMIDITY & 0xFF;
    // TEMPERATURE
    DATA_OUT[7] =  (TEMPERATURE >> 24) & 0xFF;
    DATA_OUT[8] =  (TEMPERATURE >> 16) & 0xFF;
    DATA_OUT[9] =  (TEMPERATURE >> 8) & 0xFF;
    DATA_OUT[10] =   TEMPERATURE & 0xFF;
    // HUMIDITY
    DATA_OUT[11] =  (HUMIDITY >> 24) & 0xFF;
    DATA_OUT[12] =  (HUMIDITY >> 16) & 0xFF;
    DATA_OUT[13] =  (HUMIDITY >> 8) & 0xFF;
    DATA_OUT[14] =   HUMIDITY & 0xFF;
    // PRESSURE
    DATA_OUT[15] =  (PRESSURE >> 24) & 0xFF;
    DATA_OUT[16] =  (PRESSURE >> 16) & 0xFF;
    DATA_OUT[17] =  (PRESSURE >> 8) & 0xFF; 
    DATA_OUT[18] =   PRESSURE & 0xFF;
    // WATER LEVEL
    DATA_OUT[19] = WATER_LEVEL;
    LORA_TX(DATA_OUT, 20);
    WRITE_LORA(0x01, 0x85);     // Modo RX CONTINUO 
}

// ******************** PROCESO POR COMANDO EXTERNO ********************
void PROCESS_LORA_COMMAND(uint8_t COMMAND) {
    switch(COMMAND) {
        case 0x00:      // Lee y envía todo 
            READ_AND_SEND_ALL(false); 
            break;
        case 0x01: {    // Lee LDR
            LDR = ADC_READ(true);    
            uint8_t DATA_OUT[5];
            DATA_OUT[0] = 0x01;     // Byte de dirección de origen
            DATA_OUT[1] = 0x00;     // Byte de dirección de destino     
            DATA_OUT[2] = 0x02;     // Tipo de reporte        
            DATA_OUT[3] = (LDR >> 8) & 0xFF; 
            DATA_OUT[4] = LDR & 0xFF;
            LORA_TX(DATA_OUT, 5); 
            WRITE_LORA(0x01, 0x85); 
            break;
        }
        case 0x02: {    // Lee humedad de suelo
            SOIL_HUMIDITY = ADC_READ(false);   
            uint8_t DATA_OUT[5];
            DATA_OUT[0] = 0x01;     
            DATA_OUT[1] = 0x00;     
            DATA_OUT[2] = 0x03; 
            DATA_OUT[3] = (SOIL_HUMIDITY >> 8) & 0xFF; 
            DATA_OUT[4] = SOIL_HUMIDITY & 0xFF;
            LORA_TX(DATA_OUT, 5); 
            WRITE_LORA(0x01, 0x85);
            break;
        }
        case 0x03: {    // Lee temperatura
            TEMPERATURE = BME280_SENSOR(0);
            uint8_t DATA_OUT[7];
            DATA_OUT[0] = 0x01;     
            DATA_OUT[1] = 0x00;
            DATA_OUT[2] = 0x04;  
            DATA_OUT[3] = (TEMPERATURE >> 24) & 0xFF;
            DATA_OUT[4] = (TEMPERATURE >> 16) & 0xFF;
            DATA_OUT[5] = (TEMPERATURE >> 8) & 0xFF;
            DATA_OUT[6] = TEMPERATURE & 0xFF;
            LORA_TX(DATA_OUT, 7); 
            WRITE_LORA(0x01, 0x85);
            break;    
        }
        case 0x04: {    // Lee Humedad
            HUMIDITY = BME280_SENSOR(1);
            uint8_t DATA_OUT[7];
            DATA_OUT[0] = 0x01;     
            DATA_OUT[1] = 0x00; 
            DATA_OUT[2] = 0x05; 
            DATA_OUT[3] = (HUMIDITY >> 24) & 0xFF;
            DATA_OUT[4] = (HUMIDITY >> 16) & 0xFF;
            DATA_OUT[5] = (HUMIDITY >> 8) & 0xFF;
            DATA_OUT[6] = HUMIDITY & 0xFF;
            LORA_TX(DATA_OUT, 7); 
            WRITE_LORA(0x01, 0x85);
            break;    
        }
        case 0x05: {    // Lee presión
            PRESSURE = BME280_SENSOR(2);
            uint8_t DATA_OUT[7];
            DATA_OUT[0] = 0x01;     
            DATA_OUT[1] = 0x00; 
            DATA_OUT[2] = 0x06; 
            DATA_OUT[3] = (PRESSURE >> 24) & 0xFF;
            DATA_OUT[4] = (PRESSURE >> 16) & 0xFF;
            DATA_OUT[5] = (PRESSURE >> 8) & 0xFF;
            DATA_OUT[6] = PRESSURE & 0xFF;
            LORA_TX(DATA_OUT, 7); 
            WRITE_LORA(0x01, 0x85);
            break;    
        }
        case 0x06: {    // Lee nivel de agua
            WATER_LEVEL = READ_DIGITAL();
            uint8_t DATA_OUT[4];
            DATA_OUT[0] = 0x01;     
            DATA_OUT[1] = 0x00; 
            DATA_OUT[2] = 0x07; 
            DATA_OUT[3] = (uint8_t)WATER_LEVEL; 
            LORA_TX(DATA_OUT, 4); 
            WRITE_LORA(0x01, 0x85);
            break;
        }
        default:
            READ_AND_SEND_ALL(false);
            break;
    }
}

// ******************** CAMBIAR PANTALLA ********************

void CHANGE_SCREEN(void) {
    if (!(LCDCCTL0 & LCDON)) LCDCCTL0 |= LCDON;
    clearLCD();
    switch(SENSOR_INDEX) {
        case 0: {
            char msg[16];
            char numStr[8];
            TEMPERATURE = BME280_SENSOR(0);

            intToStr(TEMPERATURE/100, numStr);

            strcpy(msg, "TEM");
            strcat(msg, " ");
            strcat(msg, numStr);

            displayStaticText(msg);
            break;
        }

        case 1: {
            char msg[16];
            char numStr[8];
            HUMIDITY = BME280_SENSOR(1);

            intToStr(HUMIDITY/1024, numStr);

            strcpy(msg, "HUM");
            strcat(msg, " ");
            strcat(msg, numStr);

            displayStaticText(msg);
            break;
        }

        case 2: {
            char msg[16];
            char numStr[8];
            PRESSURE = BME280_SENSOR(2);

            intToStr((PRESSURE/256)/100, numStr);

            strcpy(msg, "PR");
            strcat(msg, " ");
            strcat(msg, numStr);

            displayStaticText(msg);
            break;
        }

        case 3: 
            clearLCD();
            LCDCCTL0 &= ~LCDON; 
            break;
    }
}
