#include <stdint.h>

#include "board.h"
#include "stm32f103.h"

#define RCC_APB2ENR_IOPC (1u << 4)
#define RCC_APB2ENR_USART1 (1u << 14)

#define GPIOA_CRH REG32(0x40010804u)
#define GPIOA_IDR REG32(0x40010808u)
#define GPIOA_BSRR REG32(0x40010810u)
#define GPIOC_CRL REG32(0x40011000u)
#define GPIOC_IDR REG32(0x40011008u)
#define GPIOC_BSRR REG32(0x40011010u)
#define GPIOC_BRR REG32(0x40011014u)

#define USART1_SR REG32(0x40013800u)
#define USART1_DR REG32(0x40013804u)
#define USART1_BRR REG32(0x40013808u)
#define USART1_CR1 REG32(0x4001380Cu)

#define USART_SR_TXE (1u << 7)
#define USART_SR_RXNE (1u << 5)
#define USART_CR1_UE (1u << 13)
#define USART_CR1_TE (1u << 3)
#define USART_CR1_RE (1u << 2)

#define DHT11_PIN (1u << 0)

enum dht11_status {
    DHT11_OK = 0,
    DHT11_TIMEOUT,
    DHT11_CHECKSUM_ERROR,
};

static uint32_t sample_interval_ms = 2000u;
static uint32_t next_sample_at;
static uint8_t sensor_enabled = 1u;
static uint8_t stream_enabled = 1u;
static uint8_t command_length;
static char command_buffer[32];

static void gpio_config_pc0(uint32_t mode)
{
    GPIOC_CRL = (GPIOC_CRL & ~0xFu) | mode;
}

static void dht11_drive_low(void)
{
    gpio_config_pc0(0x7u);
    GPIOC_BRR = DHT11_PIN;
}

static void dht11_release(void)
{
    gpio_config_pc0(0x8u);
    GPIOC_BSRR = DHT11_PIN;
}

static uint8_t dht11_read_pin(void)
{
    return (GPIOC_IDR & DHT11_PIN) != 0u;
}

static void usart1_init(void)
{
    RCC_APB2ENR |= RCC_APB2ENR_IOPA | RCC_APB2ENR_USART1;

    GPIOA_CRH = (GPIOA_CRH & ~0xFF0u) | 0x4B0u;
    USART1_BRR = 0x45u;
    USART1_CR1 = USART_CR1_UE | USART_CR1_TE | USART_CR1_RE;
}

static void usart1_write_char(char character)
{
    while ((USART1_SR & USART_SR_TXE) == 0u) {
    }

    USART1_DR = (uint32_t)character;
}

static void usart1_write_text(const char *text)
{
    while (*text != '\0') {
        usart1_write_char(*text++);
    }
}

static void usart1_write_uint(uint32_t value)
{
    char digits[10];
    uint8_t length = 0u;

    if (value == 0u) {
        usart1_write_char('0');
        return;
    }

    while (value != 0u) {
        digits[length++] = (char)('0' + (value % 10u));
        value /= 10u;
    }

    while (length != 0u) {
        usart1_write_char(digits[--length]);
    }
}

static void usart1_write_data(uint8_t temperature, uint8_t humidity)
{
    usart1_write_text("DATA,");
    usart1_write_uint(temperature);
    usart1_write_char(',');
    usart1_write_uint(humidity);
    usart1_write_char(',');
    usart1_write_uint(board_millis);
    usart1_write_text("\r\n");
}

static void usart1_write_ok(const char *command)
{
    usart1_write_text("OK,");
    usart1_write_text(command);
    usart1_write_text("\r\n");
}

static void usart1_write_error(const char *reason)
{
    usart1_write_text("ERROR,");
    usart1_write_text(reason);
    usart1_write_text("\r\n");
}

static uint8_t text_equals(const char *left, const char *right)
{
    while (*left != '\0' && *right != '\0') {
        if (*left++ != *right++) {
            return 0u;
        }
    }

    return *left == '\0' && *right == '\0';
}

static uint8_t parse_interval(const char *text, uint32_t *interval)
{
    uint32_t value = 0u;

    if (*text == '\0') {
        return 0u;
    }

    while (*text != '\0') {
        if (*text < '0' || *text > '9') {
            return 0u;
        }

        value = value * 10u + (uint32_t)(*text - '0');
        if (value > 60000u) {
            return 0u;
        }
        ++text;
    }

    if (value < 200u) {
        return 0u;
    }

    *interval = value;
    return 1u;
}

static void handle_command(char *command)
{
    uint32_t interval;

    if (command[0] == '\0') {
        return;
    }

    if (command[0] == 'S' && command[1] == 'E' &&
        command[2] == 'T' && command[3] == '_' &&
        command[4] == 'I' && command[5] == 'N' &&
        command[6] == 'T' && command[7] == 'E' &&
        command[8] == 'R' && command[9] == 'V' &&
        command[10] == 'A' && command[11] == 'L' &&
        command[12] == ',') {
        if (parse_interval(&command[13], &interval) == 0u) {
            usart1_write_error("INVALID_INTERVAL");
            return;
        }

        sample_interval_ms = interval;
        next_sample_at = board_millis;
        usart1_write_ok(command);
        return;
    }

    if (text_equals(command, "SENSOR,ON") != 0u) {
        sensor_enabled = 1u;
        next_sample_at = board_millis;
        usart1_write_ok(command);
    } else if (text_equals(command, "SENSOR,OFF") != 0u) {
        sensor_enabled = 0u;
        usart1_write_ok(command);
    } else if (text_equals(command, "STREAM,ON") != 0u) {
        stream_enabled = 1u;
        usart1_write_ok(command);
    } else if (text_equals(command, "STREAM,OFF") != 0u) {
        stream_enabled = 0u;
        usart1_write_ok(command);
    } else {
        usart1_write_error("UNKNOWN_COMMAND");
    }
}

static void poll_commands(void)
{
    while ((USART1_SR & USART_SR_RXNE) != 0u) {
        char character = (char)USART1_DR;

        if (character == '\n' || character == '\r') {
            command_buffer[command_length] = '\0';
            handle_command(command_buffer);
            command_length = 0u;
        } else if (command_length < sizeof(command_buffer) - 1u) {
            command_buffer[command_length++] = character;
        } else {
            command_length = 0u;
            usart1_write_error("COMMAND_TOO_LONG");
        }
    }
}

static void delay_us(uint32_t microseconds)
{
    while (microseconds-- != 0u) {
        __asm volatile (
            "nop\n"
            "nop\n"
            "nop\n"
            "nop\n"
            "nop\n"
            "nop\n"
            "nop\n"
            "nop\n"
        );
    }
}

static uint8_t wait_for_level(uint8_t level, uint32_t timeout_us)
{
    while (timeout_us-- != 0u) {
        if (dht11_read_pin() == level) {
            return 1u;
        }
        delay_us(1u);
    }

    return 0u;
}

static enum dht11_status dht11_read(uint8_t *humidity, uint8_t *temperature)
{
    uint8_t data[5] = {0u, 0u, 0u, 0u, 0u};
    uint8_t index;
    uint8_t bit;

    dht11_drive_low();
    board_delay_ms(18u);
    GPIOC_BSRR = DHT11_PIN;
    delay_us(30u);
    dht11_release();

    if (wait_for_level(0u, 100u) == 0u ||
        wait_for_level(1u, 100u) == 0u ||
        wait_for_level(0u, 100u) == 0u) {
        return DHT11_TIMEOUT;
    }

    for (index = 0u; index < 5u; ++index) {
        for (bit = 0u; bit < 8u; ++bit) {
            if (wait_for_level(1u, 100u) == 0u) {
                return DHT11_TIMEOUT;
            }

            delay_us(40u);
            data[index] <<= 1u;
            if (dht11_read_pin() != 0u) {
                data[index] |= 1u;
            }

            if (wait_for_level(0u, 100u) == 0u) {
                return DHT11_TIMEOUT;
            }
        }
    }

    if ((uint8_t)(data[0] + data[1] + data[2] + data[3]) != data[4]) {
        return DHT11_CHECKSUM_ERROR;
    }

    *humidity = data[0];
    *temperature = data[2];
    return DHT11_OK;
}

static void show_failure(uint32_t now)
{
    board_led0_write(0u);
    board_led1_write((uint8_t)((now / 100u) & 1u));
}

int main(void)
{
    uint8_t humidity;
    uint8_t temperature;
    enum dht11_status status;

    board_time_init();
    board_init_leds();
    usart1_init();
    RCC_APB2ENR |= RCC_APB2ENR_IOPC;
    dht11_release();
    board_enable_interrupts();
    next_sample_at = board_millis;
    usart1_write_text("READY,DAQ_DHT11\r\n");

    for (;;) {
        uint32_t now = board_millis;

        poll_commands();

        if (sensor_enabled != 0u &&
            (int32_t)(now - next_sample_at) >= 0) {
            next_sample_at = now + sample_interval_ms;
            status = dht11_read(&humidity, &temperature);

            if (status == DHT11_OK) {
                board_led0_write(1u);
                board_led1_write(0u);
                if (stream_enabled != 0u) {
                    usart1_write_data(temperature, humidity);
                }
            } else {
                show_failure(now);
                if (status == DHT11_TIMEOUT) {
                    usart1_write_error("DHT11_TIMEOUT");
                } else {
                    usart1_write_error("DHT11_CHECKSUM");
                }
            }
        }
    }
}
