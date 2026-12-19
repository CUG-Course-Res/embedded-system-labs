#include "board.h"

static void alternating_cycle(void)
{
    board_led0_write(1u);
    board_led1_write(0u);
    board_delay_ms(150u);

    board_led0_write(0u);
    board_led1_write(1u);
    board_delay_ms(150u);
}

static void synchronous_cycle(void)
{
    board_led0_write(1u);
    board_led1_write(1u);
    board_delay_ms(150u);

    board_led0_write(0u);
    board_led1_write(0u);
    board_delay_ms(150u);
}

int main(void)
{
    board_time_init();
    board_init_leds();

    for (;;) {
        for (uint8_t count = 0u; count < 10u; ++count) {
            alternating_cycle();
        }

        for (uint8_t count = 0u; count < 10u; ++count) {
            synchronous_cycle();
        }
    }
}
