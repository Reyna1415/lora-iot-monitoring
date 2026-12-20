// ******************** LIBRERÍAS ********************
#include <msp430.h> 
#include <stdint.h>
#include <stdbool.h>

// ******************** LECTURA SENSORES ANALOGOS ********************
uint16_t ADC_READ(bool SENSOR) { 
    if (SENSOR) ADC12MCTL0 = ADC12INCH_10;  // Sensor LDR ADC canal 10 (P9.2) 
    else ADC12MCTL0 = ADC12INCH_11;         // Sensor humedad ADC canal 10 (P9.3)
    ADC12CTL0 |= ADC12ENC | ADC12SC;        // Empieza conversión y muestreo
    while (ADC12CTL1 & ADC12BUSY);          // Espera mientra hace la conversión
    uint16_t SENSOR_VALUE = ADC12MEM0;
    ADC12CTL0 &= ~ADC12ENC;                 // Deshabilita conversión
    return SENSOR_VALUE;
}

// ******************** INICIALIZACIÓN DE ADC ********************
void ADC_INIT(void) {
    ADC12CTL0 = ADC12ON | ADC12SHT0_4;      // Enciende ADC y tiempo de muestreo a 16 ciclos 
    ADC12CTL1 = ADC12SHP | ADC12CONSEQ_0;   // Fuente de la señal por el tiempo de muestreo y canal úinco
    ADC12CTL2 = ADC12RES1;                  // Resolución de 12 bits
    P9SEL0 |= (BIT2 | BIT3);                // Configuración de pines analógicos 
    P9SEL1 |= (BIT2 | BIT3);                // (LDR = P9.2) (Humedad análogo = P9.3)
}   
