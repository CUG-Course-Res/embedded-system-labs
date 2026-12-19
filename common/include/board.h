#ifndef BOARD_H
#define BOARD_H

#include <stdint.h>

extern volatile uint32_t board_millis;

void board_time_init(void);
void board_delay_ms(uint32_t milliseconds);

void board_init_leds(void);
void board_led0_write(uint8_t on);
void board_led1_write(uint8_t on);

void board_init_keys(void);
uint8_t board_key0_is_pressed(void);
uint8_t board_key1_is_pressed(void);

void board_init_key_interrupts(void);
void board_enable_interrupts(void);

#endif
