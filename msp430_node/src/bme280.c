// ******************** LIBRERÍAS ********************
#include <msp430.h>
#include <stdint.h>

#define BME280_ADDR 0x76    // Dirección del sensor para I2C

// VARIABLES PARA CALIBRACIÓN (Globales)
int32_t t_fine; uint16_t dig_T1; int16_t dig_T2, dig_T3;                                    //Temperatura            
uint16_t dig_P1; int16_t dig_P2, dig_P3, dig_P4, dig_P5, dig_P6, dig_P7, dig_P8, dig_P9;    //Presión
uint8_t  dig_H1, dig_H3; int16_t dig_H2, dig_H4, dig_H5; int8_t dig_H6;                     //Humedad

// ******************* FUNCIONES ********************
void I2C_INIT(void);
void BME280_INIT(void);
void WRITE_BME280 (uint8_t REG, uint8_t VALUE);
uint8_t READ_BME280 (uint8_t REG);
uint16_t READ_BME280_LE(uint8_t REG);
void READ_BME280_BLOCK(uint8_t START_REG, uint8_t *BUFFER, uint8_t NUM_OF_REG);
void READ_BME280_COMPENSATION_PARAMETERS(void);
int32_t BME280_TEMPERATURE_RAW(void);
int32_t BME280_TEMPERATURE(int32_t adc_T);
int32_t BME280_PRESSURE_RAW(void);
uint32_t BME280_PRESSURE(int32_t adc_P);
int32_t BME280_HUMIDITY_RAW(void);
uint32_t BME280_HUMIDITY(int32_t adc_H);
int32_t BME280_SENSOR(uint8_t OPTION);

// ******************** CONFIGURAICÓN I2C ********************
void I2C_INIT(void) {
    P1SEL0 |= BIT6 | BIT7;                      // SDA=P1.6, SCL=P1.7
    P1SEL1 &= ~(BIT6 | BIT7);
    UCB0CTLW0 = UCSWRST;                        // Resetea registro para I2C
    UCB0CTLW0 |= UCMST | UCMODE_3 | UCSYNC;     // Maestro I2C modo síncrono
    UCB0CTLW0 |= UCSSEL__SMCLK;                 // Reloj SMCLK
    UCB0BRW = 10;                               // SMCLK(1MHz)/10 = 100kHz
    UCB0CTLW0 &= ~UCSWRST;     
}

// ******************** CONFIGURAICÓN BME280 ********************
void BME280_INIT(void) {
    WRITE_BME280(0xF2, 0x02);   // ctrl_hum: humedad oversampling ×2
    WRITE_BME280(0xF4, 0x5F);   // ctrl_meas: temp ×4, presión ×4, modo normal
    WRITE_BME280(0xF5, 0xA0);   // config: standby 1000 ms, filtro off
}

// ******************** ESCRITURA DEL SENSOR BME280 ********************
void WRITE_BME280 (uint8_t REG, uint8_t VALUE) {
    UCB0I2CSA = BME280_ADDR;            // Asignar dirección del esclavo
    UCB0IFG &= ~(UCTXIFG0 | UCRXIFG0);  // Limpia banderas
    UCB0CTLW0 |= UCTR | UCTXSTT;        // Modo de escritura, y condición de start
    while (!(UCB0IFG & UCTXIFG0));      // Espera que la transmisión esté lista
    UCB0TXBUF = REG;                    // Carga el registro a leer 
    while (!(UCB0IFG & UCTXIFG0));    
    UCB0TXBUF = VALUE;                  // Envía el valor
    while (!(UCB0IFG & UCTXIFG0));    
    UCB0CTLW0 |= UCTXSTP;               // Condición de stop
    while (UCB0CTLW0 & UCTXSTP);        // Espera fin de STOP
}    

// ******************** LECTURA DEL SENSOR BME280 ********************
uint8_t READ_BME280 (uint8_t REG) {
    UCB0I2CSA = BME280_ADDR;            // Asignar dirección del esclavo
    UCB0IFG &= ~(UCTXIFG0 | UCRXIFG0);  // Limpia banderas
    // ESCRITURA
    UCB0CTLW0 |= UCTR | UCTXSTT;        // Modo de escritura, y condición de start
    while (!(UCB0IFG & UCTXIFG0));      // Espera que la transmisión esté lista
    UCB0TXBUF = REG;                    // Carga el registro a leer 
    while (!(UCB0IFG & UCTXIFG0));  

    // LECTURA
    UCB0CTLW0 &= ~UCTR;                 // Modo de lectura             
    UCB0CTLW0 |= UCTXSTT;               // Condición de start
    while (UCB0CTLW0 & UCTXSTT);        // Espera que el start se complete
    UCB0CTLW0 |= UCTXSTP;               // Condición de stop
    while (!(UCB0IFG & UCRXIFG0));
    return UCB0RXBUF;                   // Devuelve el valor del sensor (RX BUFFER)
}

// ******************** LECTURA DEL SENSOR BME280 POR BLOQUES ********************
void READ_BME280_BLOCK(uint8_t REG_START, uint8_t *BUFFER, uint8_t NUM_OF_REG) {
    UCB0I2CSA = BME280_ADDR;            // Asignar dirección del esclavo
    UCB0IFG &= ~(UCTXIFG0 | UCRXIFG0);  // Limpia banderas
    // ESCRITURA
    UCB0CTLW0 |= UCTR | UCTXSTT;        // Modo de escritura, y condición de start
    while (!(UCB0IFG & UCTXIFG0));      // Espera que la transmisión esté lista
    UCB0TXBUF = REG_START;              // Carga el primer registro a leer 
    while (!(UCB0IFG & UCTXIFG0));

    // LECTURA
    UCB0CTLW0 &= ~UCTR;                 // Modo de lectura 
    UCB0CTLW0 |= UCTXSTT;               // Condición de start
    while (UCB0CTLW0 & UCTXSTT);        // Espera que el start se complete

    uint8_t i;  
    for (i = 0; i < NUM_OF_REG; i++) {
        if (i == NUM_OF_REG - 1) UCB0CTLW0 |= UCTXSTP; // Condición de stop en último byte
        while (!(UCB0IFG & UCRXIFG0));
        BUFFER[i] = UCB0RXBUF;
    }
}

// ******************** TEMPERATURA ********************
int32_t BME280_TEMPERATURE(int32_t adc_T) { 
    int32_t var1, var2, t; 
    var1 = ((((adc_T>>3) - ((int32_t)dig_T1<<1))) * ((int32_t)dig_T2)) >> 11; 
    var2 = (((((adc_T>>4) - ((int32_t)dig_T1)) * ((adc_T>>4) - ((int32_t)dig_T1))) >> 12) * ((int32_t)dig_T3)) >> 14; 
    t_fine = var1 + var2; 
    t = (t_fine * 5 + 128) >> 8; 
    return t; 
}

// ******************** PRESIÓN ********************
uint32_t BME280_PRESSURE(int32_t adc_P) { 
    int64_t var1, var2, p; 
    var1 = ((int64_t)t_fine) - 128000; 
    var2 = var1 * var1 * (int64_t)dig_P6; 
    var2 = var2 + ((var1*(int64_t)dig_P5)<<17); 
    var2 = var2 + (((int64_t)dig_P4)<<35); 
    var1 = ((var1 * var1 * (int64_t)dig_P3)>>8) + ((var1 * (int64_t)dig_P2)<<12); 
    var1 = (((((int64_t)1)<<47)+var1))*((int64_t)dig_P1)>>33; 
    if (var1 == 0) return 0;
    p = 1048576-adc_P; 
    p = (((p<<31)-var2)*3125)/var1; 
    var1 = (((int64_t)dig_P9) * (p>>13) * (p>>13)) >> 25; 
    var2 = (((int64_t)dig_P8) * p) >> 19; 
    p = ((p + var1 + var2) >> 8) + (((int64_t)dig_P7)<<4); 
    return (uint32_t)p; 
}

// ******************* HUMEDAD ********************
uint32_t BME280_HUMIDITY(int32_t adc_H) { 
    int32_t v_x1_u32r; 
    v_x1_u32r = (t_fine - ((int32_t)76800));
    v_x1_u32r = (((((adc_H << 14) - (((int32_t)dig_H4) << 20) - (((int32_t)dig_H5) 
        * v_x1_u32r)) + ((int32_t)16384)) >> 15) 
        * (((((((v_x1_u32r * ((int32_t)dig_H6)) >> 10) 
        * (((v_x1_u32r * ((int32_t)dig_H3)) >> 11) + ((int32_t)32768))) >> 10) + ((int32_t)2097152)) 
        * ((int32_t)dig_H2) + 8192) >> 14)); 
    v_x1_u32r = (v_x1_u32r - (((((v_x1_u32r >> 15) * (v_x1_u32r >> 15)) >> 7) * ((int32_t)dig_H1)) >> 4)); 
    v_x1_u32r = (v_x1_u32r < 0 ? 0 : v_x1_u32r); 
    v_x1_u32r = (v_x1_u32r > 419430400 ? 419430400 : v_x1_u32r); 
    return (uint32_t)(v_x1_u32r>>12); 
}

// ******************* Little Endian (1.LSB 2.MSB) ********************
uint16_t READ_BME280_LE(uint8_t REG) {
    uint8_t LSB = READ_BME280(REG);
    uint8_t MSB = READ_BME280(REG+1);
    return (MSB << 8) | LSB;
}

// ******************* PARÁMETROS NECESARIOS PARA COMPENSACIÓN ********************
void READ_BME280_COMPENSATION_PARAMETERS(void) {
    // Temperatura
    dig_T1 = READ_BME280_LE(0x88);
    dig_T2 = (int16_t)READ_BME280_LE(0x8A);
    dig_T3 = (int16_t)READ_BME280_LE(0x8C);

    // Presión
    dig_P1 = READ_BME280_LE(0x8E);
    dig_P2 = (int16_t)READ_BME280_LE(0x90);
    dig_P3 = (int16_t)READ_BME280_LE(0x92);
    dig_P4 = (int16_t)READ_BME280_LE(0x94);
    dig_P5 = (int16_t)READ_BME280_LE(0x96);
    dig_P6 = (int16_t)READ_BME280_LE(0x98);
    dig_P7 = (int16_t)READ_BME280_LE(0x9A);
    dig_P8 = (int16_t)READ_BME280_LE(0x9C);
    dig_P9 = (int16_t)READ_BME280_LE(0x9E);

    // Humedad
    dig_H1 = READ_BME280(0xA1);
    dig_H2 = (int16_t)READ_BME280_LE(0xE1);
    dig_H3 = READ_BME280(0xE3);    
    dig_H4 = (int16_t)((READ_BME280(0xE4) << 4) | (READ_BME280(0xE5) & 0x0F));
    dig_H5 = (int16_t)((READ_BME280(0xE6) << 4) | ((READ_BME280(0xE5) >> 4) & 0x0F));
    dig_H6 = (int8_t)READ_BME280(0xE7);
}


// ******************* OBTENER VALORES ********************
int32_t BME280_SENSOR(uint8_t OPTION) {
    uint8_t BUFFER[3];
    int32_t VALUE = 0;
    switch (OPTION) {
        case 0:     // Temperatura
            READ_BME280_BLOCK(0xFA, BUFFER, 3);
            VALUE = BME280_TEMPERATURE(((int32_t)BUFFER[0] << 12) | ((int32_t)BUFFER[1] << 4) | (BUFFER[2] >> 4));
            break;
        case 1:     // Humedad 
            READ_BME280_BLOCK(0xFD, BUFFER, 2);
            VALUE = BME280_HUMIDITY(((int32_t)BUFFER[0] << 8) | BUFFER[1]);
            break;
        case 2:     // Presión
            READ_BME280_BLOCK(0xF7, BUFFER, 3);
            VALUE = BME280_PRESSURE(((int32_t)BUFFER[0] << 12) | ((int32_t)BUFFER[1] << 4) | (BUFFER[2] >> 4));
            break;
        }
    return VALUE;
}  
