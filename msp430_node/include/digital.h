#include <stdint.h>
#include <stdbool.h>

#ifndef DIGITAL_H
#define DIGITAL_H

extern volatile uint8_t TIMER_READY;
extern volatile uint8_t LORA_COMMAND_RECEIVED;
extern volatile uint8_t REFRESH_LCD;
extern volatile uint8_t SENSOR_INDEX;  
extern volatile uint8_t LCD_ON_OFF;   

void DIGITAL_SETUP (void);
void TIMER_INIT (void);
bool READ_DIGITAL (void);

#endif
