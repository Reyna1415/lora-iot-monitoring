#include <stdint.h>

#ifndef LORA_H
#define LORA_H

void SPI_INIT(void);
void LORA_INIT(void);
void WRITE_LORA(uint8_t ADDRESS, uint8_t VALUE);
void LORA_TX(uint8_t *DATA, uint8_t LENGTH);
uint8_t LORA_RX(uint8_t *BUFFER);

#endif
