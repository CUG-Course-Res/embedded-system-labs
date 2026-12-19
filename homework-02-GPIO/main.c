#include "board.h"

static void wait_for_key_release(void)
{
    board_delay_ms(20u);

    while (board_key0_is_pressed() || board_key1_is_pressed()) {
        board_delay_ms(5u);
    }

    board_delay_ms(20u);
}

int main(void)
{
    uint8_t led0_on = 0u;
    uint8_t led1_on = 0u;

    board_time_init();
    board_init_leds();
    board_init_keys();

    for (;;) {
        if (board_key0_is_pressed()) {
            led0_on = (uint8_t)!led0_on;
            board_led0_write(led0_on);
            wait_for_key_release();
        }

        if (board_key1_is_pressed()) {
            led1_on = (uint8_t)!led1_on;
            board_led1_write(led1_on);
            wait_for_key_release();
        }

        board_delay_ms(1u);
    }
}
