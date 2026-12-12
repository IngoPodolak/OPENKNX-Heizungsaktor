#pragma once
// Hardware-Beschreibung für OpenKNX: Controllerfront des HZA-12 (RP2040, NanoBCU)

#ifdef BOARD_HZA12
    #define DEVICE_ID "HZA-12"
    #define HARDWARE_NAME "HZA-12"
    #define DEVICE_NAME "Heizungsaktor HZA-12, 12 Kanäle, 6 TE"

    #define PROG_LED_PIN 9
    #define PROG_LED_PIN_ACTIVE_ON HIGH
    #define PROG_BUTTON_PIN 10
    #define PROG_BUTTON_PIN_INTERRUPT_ON FALLING

    #define KNX_UART_NUM 0
    #define KNX_UART_TX_PIN 0
    #define KNX_UART_RX_PIN 1
    #define SAVE_INTERRUPT_PIN 2
#endif
