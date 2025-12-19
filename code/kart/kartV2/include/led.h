#ifndef LED_H
#define LED_H

#ifdef __cplusplus
extern "C" {
#endif

#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <freertos/queue.h>
#include <stdint.h>
#include <driver/gpio.h>

#define LED_GPIO_PIN GPIO_NUM_48
#define LED_TASK_DELAY_MS 100  // LED task update rate

// LED command types
typedef enum {
    LED_CMD_ON,
    LED_CMD_OFF,
    LED_CMD_BLINK,
    LED_CMD_TOGGLE,
    LED_CMD_SET_COLOR
} led_command_type_t;

// LED message structure
typedef struct {
    led_command_type_t command;
    uint16_t duration_ms;  // For blink
    uint8_t r;             // Red channel
    uint8_t g;             // Green channel
    uint8_t b;             // Blue channel
} led_message_t;

// Global queue handle
extern QueueHandle_t led_queue;

// Function prototypes
void TaskLed(void *pvParameters);
void led_init(void);
void led_send_command(led_command_type_t cmd, uint16_t duration_ms);
void led_set_color(uint8_t r, uint8_t g, uint8_t b);

#ifdef __cplusplus
}
#endif

#endif // LED_H
