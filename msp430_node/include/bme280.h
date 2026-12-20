#include <stdint.h>

#ifndef BME280_H
#define BME280_H

void I2C_INIT(void);
void BME280_INIT(void);
void READ_BME280_COMPENSATION_PARAMETERS(void);
int32_t BME280_SENSOR(uint8_t OPTION);

#endif
