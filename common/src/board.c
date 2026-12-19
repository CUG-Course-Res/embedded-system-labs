#include "board.h"
#include "stm32f103.h"

volatile uint32_t board_millis;

static void gpio_config_pin(volatile uint32_t *control, uint8_t pin, uint32_t mode)
{
    uint32_t shift = (uint32_t)(pin & 7u) * 4u;
    *control = (*control & ~(0xFu << shift)) | (mode << shift);
}

void board_time_init(void)
{
    board_millis = 0u;

    SYST_CSR = 0u;
    SYST_RVR = 8000u - 1u;
    SYST_CVR = 0u;
    SYST_CSR = SYST_CSR_CLKSOURCE | SYST_CSR_TICKINT | SYST_CSR_ENABLE;
}

void SysTick_Handler(void)
{
    ++board_millis;
}

void board_delay_ms(uint32_t milliseconds)
{
    uint32_t start = board_millis;

    while ((uint32_t)(board_millis - start) < milliseconds) {
    }
}

void board_init_leds(void)
{
    RCC_APB2ENR |= RCC_APB2ENR_IOPB | RCC_APB2ENR_IOPE;

    gpio_config_pin(&GPIOB_CRL, 5u, 0x2u);
    gpio_config_pin(&GPIOE_CRL, 5u, 0x2u);

    board_led0_write(0u);
    board_led1_write(0u);
}

void board_led0_write(uint8_t on)
{
    if (on != 0u) {
        GPIOB_BRR = LED0_PIN;
    } else {
        GPIOB_BSRR = LED0_PIN;
    }
}

void board_led1_write(uint8_t on)
{
    if (on != 0u) {
        GPIOE_BRR = LED1_PIN;
    } else {
        GPIOE_BSRR = LED1_PIN;
    }
}

void board_init_keys(void)
{
    RCC_APB2ENR |= RCC_APB2ENR_IOPE;

    gpio_config_pin(&GPIOE_CRL, 3u, 0x8u);
    gpio_config_pin(&GPIOE_CRL, 4u, 0x8u);
    GPIOE_BSRR = KEY0_PIN | KEY1_PIN;
}

uint8_t board_key0_is_pressed(void)
{
    return (GPIOE_IDR & KEY0_PIN) == 0u;
}

uint8_t board_key1_is_pressed(void)
{
    return (GPIOE_IDR & KEY1_PIN) == 0u;
}

void board_init_key_interrupts(void)
{
    board_init_keys();
    RCC_APB2ENR |= RCC_APB2ENR_AFIO;

    AFIO_EXTICR1 = (AFIO_EXTICR1 & ~(0xFu << 12)) | (0x4u << 12);
    AFIO_EXTICR2 = (AFIO_EXTICR2 & ~0xFu) | 0x4u;

    EXTI_IMR |= EXTI_LINE3 | EXTI_LINE4;
    EXTI_RTSR &= ~(EXTI_LINE3 | EXTI_LINE4);
    EXTI_FTSR |= EXTI_LINE3 | EXTI_LINE4;
    EXTI_PR = EXTI_LINE3 | EXTI_LINE4;

    NVIC_ISER0 = (1u << 9) | (1u << 10);
}

void board_enable_interrupts(void)
{
    __asm volatile ("cpsie i");
}
