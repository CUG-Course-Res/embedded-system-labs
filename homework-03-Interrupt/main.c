#include "board.h"
#include "stm32f103.h"

static volatile uint8_t key0_event;
static volatile uint8_t key1_event;
static volatile uint32_t last_key0_irq;
static volatile uint32_t last_key1_irq;

static uint8_t led0_on;
static uint8_t led1_on;
static uint8_t led0_blinking;
static uint8_t led1_blinking;
static uint32_t led0_next_toggle;
static uint32_t led1_next_toggle;

void EXTI4_IRQHandler(void)
{
    if ((EXTI_PR & EXTI_LINE4) != 0u) {
        EXTI_PR = EXTI_LINE4;

        if ((uint32_t)(board_millis - last_key0_irq) >= 50u) {
            last_key0_irq = board_millis;
            key0_event = 1u;
        }
    }
}

void EXTI3_IRQHandler(void)
{
    if ((EXTI_PR & EXTI_LINE3) != 0u) {
        EXTI_PR = EXTI_LINE3;

        if ((uint32_t)(board_millis - last_key1_irq) >= 50u) {
            last_key1_irq = board_millis;
            key1_event = 1u;
        }
    }
}

static void handle_key_events(void)
{
    uint32_t now = board_millis;

    if (key0_event != 0u) {
        key0_event = 0u;
        led0_blinking = (uint8_t)!led0_blinking;
        led0_on = led0_blinking;
        board_led0_write(led0_on);
        led0_next_toggle = now + 200u;
    }

    if (key1_event != 0u) {
        key1_event = 0u;
        led1_blinking = (uint8_t)!led1_blinking;
        led1_on = led1_blinking;
        board_led1_write(led1_on);
        led1_next_toggle = now + 500u;
    }
}

static void update_blinking(void)
{
    uint32_t now = board_millis;

    if (led0_blinking && (int32_t)(now - led0_next_toggle) >= 0) {
        led0_on = (uint8_t)!led0_on;
        board_led0_write(led0_on);
        led0_next_toggle += 200u;
    }

    if (led1_blinking && (int32_t)(now - led1_next_toggle) >= 0) {
        led1_on = (uint8_t)!led1_on;
        board_led1_write(led1_on);
        led1_next_toggle += 500u;
    }
}

int main(void)
{
    board_time_init();
    board_init_leds();
    board_init_key_interrupts();
    board_enable_interrupts();

    for (;;) {
        handle_key_events();
        update_blinking();
    }
}
