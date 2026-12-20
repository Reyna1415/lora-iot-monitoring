// ******************** LIBRERÍAS ********************
#include <msp430.h> 
#include "digital.h"
#include <stdbool.h>

// ******************** VARIABLES ********************
#define DIGITAL_S1      BIT4    // Entrada digital en P1.4
#define RED_LED         BIT0    // LED interna roja en P1.0
#define GREEN_LED       BIT7    // LED interna verde en P9.7
#define BUTTON_1        BIT1    // Botón en P1.1
volatile uint16_t SEG_COUNT = 0;
const uint16_t TIME_TO_SEND = 900;  // 15 minutos (15 * 60 = 900)
static volatile uint8_t BOTON_AUX = 0;
 
// ******************** INICIALIZACIÓN DIGITAL ********************
void DIGITAL_SETUP (void) {    
    P1DIR &= ~(BUTTON_1 | DIGITAL_S1);  // Indica como entradas digitales
    P1REN |= (BUTTON_1 | DIGITAL_S1);   // Indicando un pullup por software
    P1OUT |= (BUTTON_1 | DIGITAL_S1);

    P1IES &= ~(BUTTON_1);   // Interrupción por flanco de bajada 
    P1IFG &= ~(BUTTON_1);   // Limpieza de banderas
    P1IE  |= (BUTTON_1);    // Habilitar interrupción

}

// ******************** LECTURA DIGITAL ********************
bool READ_DIGITAL (void) {
    bool BUTTON_STATE = false;
    if (!(P1IN & DIGITAL_S1)) {
        BUTTON_STATE = true;
    } else {
        BUTTON_STATE = false;
    }
    return BUTTON_STATE;
}

// ******************** INICIALIZACIÓN DEL TIMER ********************
void TIMER_INIT (void) {
    TA0CCR0 = 32768 - 1;                    // 1 Segundo
    TA0CCTL0 = CCIE;                        // Habilita interrupción
    TA0CTL = MC__UP | TASSEL__ACLK | TACLR; // Reinicia en 0 el timer
    _BIS_SR(GIE);
}

// ******************** INTERRUPCIÓN POR TIEMPO ********************
#pragma vector = TIMER0_A0_VECTOR
__interrupt void Timer0_ISR(void) {
    SEG_COUNT++;
    if (SEG_COUNT >= TIME_TO_SEND){
        SEG_COUNT = 0;
        TIMER_READY = 1;    // Avisa al main que es hora de leer sensores
    }
}

// ******************** INTERRUPCIÓN PUERTO 1 ********************
#pragma vector = PORT1_VECTOR
__interrupt void Port_1_ISR(void) {
    
    // INTERRUPCIÓN POR RX
    if (P1IFG & BIT5) {
        LORA_COMMAND_RECEIVED = 1;  // Avisa al main que es hora de leer un comando
        P1IFG &= ~BIT5;             // Limpia bandera    
    }

    // Interrupción por botón
    else if (P1IFG & BUTTON_1) {
        BOTON_AUX = BUTTON_1;        // Marcamos que BUTTON_1 fue el origen
        
        P1IE &= ~BUTTON_1;           // Deshabilitamos interrupción 
        P1IFG &= ~BUTTON_1;          // Limpiamos su bandera
        
        WDTCTL = WDT_ADLY_250;        // Iniciamos timer de 16ms para debouncing
        SFRIE1 |= WDTIE;             // Activa el watchdog en modo de temporizador de intervalo
    }
    
}

// ******************** INTERRUPCIÓN WATCHDOG ********************
#pragma vector = WDT_VECTOR
__interrupt void WDT_ISR(void) {
    SFRIE1 &= ~WDTIE;               // Desactivamos modo temporizador de intervalo
    WDTCTL = WDTPW | WDTHOLD;    

    if (BOTON_AUX & BUTTON_1) {
        if (P1IN & BUTTON_1) {     
            SENSOR_INDEX++; 
            if (SENSOR_INDEX > 4) SENSOR_INDEX = 0;
            REFRESH_LCD = 1; // Avisar al main que algo cambió
        }
    }

    BOTON_AUX = 0;               
    P1IE |= (BUTTON_1);     // Habilitamos interrupción
}
