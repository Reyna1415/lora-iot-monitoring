#include <msp430.h> 
#include <stdbool.h>
#include <stdint.h>

#ifndef ANALOG_SENSORS_H
#define ANALOG_SENSORS_H

void ADC_INIT(void);
uint16_t ADC_READ(bool);

#endif
