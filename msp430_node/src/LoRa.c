// ******************** LIBRERÍAS ********************
#include <msp430.h>
#include <stdint.h>
#include "LoRa.h"

// ******************** REGISTROS LORA ********************
#define _RegOpMode          0x01
#define _RegPaConfig        0x09
#define _RegModemConfig1    0x1D
#define _RegModemConfig2    0x1E
#define _RegIrqFlags        0x12
#define _RegFifoAddrPtr     0x0D
#define _RegFifo            0x00
#define _RegPayloadLength   0x22
#define _FifoTxBaseAddr     0x0E
#define _FifoRxBaseAddr     0x0F
#define _RegRxNbBytes       0x13

// HIGH-LOW DE CHIP SELECT PARA LORA (P2.3)
#define CS_PORT_OUT   P2OUT
#define CS_BIT        BIT3
#define CS_LOW()   (CS_PORT_OUT &= ~CS_BIT) 
#define CS_HIGH()  (CS_PORT_OUT |= CS_BIT) 

// ******************** FUNCIONES ********************
void SPI_INIT(void);
void LORA_INIT(void);
void WRITE_LORA(uint8_t ADDRESS, uint8_t VALUE);
uint8_t READ_LORA(uint8_t ADDRESS);
void LORA_TX(uint8_t *DATA, uint8_t LENGTH);
uint8_t LORA_RX(uint8_t *BUFFER);

// ******************** CONFIGURAICÓN SPI ********************
void SPI_INIT(void) {
    P2DIR |= CS_BIT;                // P2.3 Como salida (Chip select)                   
    P2SEL0 |= BIT0 | BIT1 | BIT2;   // P2.0=SIMO, P2.1=SOMI, P2.2=CLK
    P2SEL1 &= ~(BIT0 | BIT1 | BIT2);
    UCA0CTLW0 = UCSWRST;            // Resetea registro para SPI
    UCA0CTLW0 |= UCMST | UCMODE_0 | UCSYNC | UCMSB | UCSSEL__SMCLK; // Maestro, SPI (3 Wire), Síncrono, MSB, Reloj SMCLK  
    UCA0BRW = 10;                   // SMCLK(1MHz)/10 = 100kHz
    UCA0CTLW0 &= ~UCSWRST;          // Quitar Reset
}

// ******************** CONFIGURACIÓN LORA ********************
void LORA_INIT(void) {
    WRITE_LORA(_RegOpMode, 0x80);       // Lora + Sleep
    __delay_cycles(10000);              // Pausa breve    
    WRITE_LORA(_RegOpMode, 0x81);       //LoRa + Standby
    // Frecuencia 434 MHz
    WRITE_LORA(0x06, 0x6C);             // RegFrfMsb
    WRITE_LORA(0x07, 0x80);             // RegFrfMid
    WRITE_LORA(0x08, 0x00);             // RegFrfLsb
    WRITE_LORA(_RegPaConfig, 0x8F);     // PA_BOOST, 17 dBm
    WRITE_LORA(_RegModemConfig1, 0x72); // BW=125kHz, CR=4/5
    WRITE_LORA(_RegModemConfig2, 0x74); // SF=7, CRC Activo
    WRITE_LORA(_FifoTxBaseAddr, _RegFifo);  // Escribe la dirección base en el bufer FIFO
    WRITE_LORA(_FifoRxBaseAddr, _RegFifo);  // Lee la dirección base en el bufer FIFO

    // Configuración del Pin de Interrupción DIO0 (P1.5)
    P1DIR &= ~BIT5;     // Entrada digital
    P1SEL0 &= ~BIT5; 
    P1SEL1 &= ~BIT5; 
    P1REN |= BIT5;      // Indicando un pulldown por software
    P1OUT &= ~BIT5;     
    P1IES &= ~BIT5;     // Flanco de subida
    P1IE |= BIT5;       // Habilitar interrupción en el Pin 1.5
    P1IFG &= ~BIT5;     // Limpiar bandera de interrupción

    WRITE_LORA(_RegOpMode, 0x85); // Modo RX CONTINUO 

}

// ******************** ESCRITURA DEL LORA ********************
void WRITE_LORA(uint8_t ADDRESS, uint8_t VALUE) {
    CS_LOW();                       // Activar chip select
    UCA0TXBUF = ADDRESS | 0x80;     // MSB=1 de escritura 
    while (!(UCA0IFG & UCRXIFG));   // Esperar transmisión
    (void)UCA0RXBUF;                // Limpia el bufer
    UCA0TXBUF = VALUE;              // Escribe el valor al buffer
    while (!(UCA0IFG & UCRXIFG));
    (void)UCA0RXBUF;
    CS_HIGH();                      // Desactivar chip select
}

// ******************** LECTURA DEL LORA ********************
uint8_t READ_LORA(uint8_t ADDRESS) {
    uint8_t VALUE;
    CS_LOW();                       // Activar chip select
    UCA0TXBUF = ADDRESS & 0x7F;     // MSB=0 DE lectura
    while (!(UCA0IFG & UCRXIFG));   // Esperar transmisión
    (void)UCA0RXBUF;                // Limpia el buffer
    UCA0TXBUF = 0x00;               // Genera ciclos de reloj del esclavo
    while (!(UCA0IFG & UCRXIFG));
    VALUE = UCA0RXBUF;              // Obtiene el valor del buffer
    CS_HIGH();                      // Desactivar chip select
    return VALUE;
}

// ******************** ENVÍO DE DATOS ********************
void LORA_TX(uint8_t *DATA, uint8_t LENGTH) {
    WRITE_LORA(_RegOpMode, 0x81);               // LoRa + Standby
    WRITE_LORA(_RegIrqFlags, 0xFF);             // Limpiar banderas 
    WRITE_LORA(_RegFifoAddrPtr, 0x00);          // Poner el puntero de escritura al inicio del FIFO
    // Cargar datos en el FIFO
    uint8_t i;
    for (i = 0; i < LENGTH; i++) {
        WRITE_LORA(_RegFifo, DATA[i]);  
    }
    WRITE_LORA(_RegPayloadLength, LENGTH);      // Tamaño del Payload
    WRITE_LORA(_RegOpMode, 0x83);               // LoRa + TX           
    while (!(READ_LORA(_RegIrqFlags) & BIT3));  //Esperar transmisión (TxDone flag = bit 3)   
    WRITE_LORA(_RegIrqFlags, BIT3);             // Limpiar solo bandera TxDone
    WRITE_LORA(_RegOpMode, 0x81);               // LoRa + Standby
}

// ******************** RECEPCIÓN DE DATOS ********************
uint8_t LORA_RX(uint8_t *BUFFER) {
    uint8_t LENGTH;
    uint8_t CURRENT_ADDR;

    WRITE_LORA(_RegOpMode, 0x85);               // Modo RX CONTINUO 
    while (!(READ_LORA(_RegIrqFlags) & BIT6));  // Esperar recepción (RxDone flag = bit 6) 
    CURRENT_ADDR = READ_LORA(0x10);             // RegFifoRxCurrentAddr
    WRITE_LORA(_RegFifoAddrPtr, CURRENT_ADDR);  

    // Leer longitud y extraer datos
    LENGTH = READ_LORA(_RegRxNbBytes); 
    uint8_t i;
    for (i = 0; i < LENGTH; i++) {
        BUFFER[i] = READ_LORA(_RegFifo);
    }

    WRITE_LORA(_RegIrqFlags, 0xFF);             // Limpiar banderas
    return LENGTH;
}
