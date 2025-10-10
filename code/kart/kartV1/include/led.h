#ifndef LED_H
#define LED_H

#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <freertos/queue.h>
#include <stdint.h>

#define LED_GPIO_PIN 48
#define LED_STRIP_LENGTH 1  // ESP32-S3 Super Mini has 1 RGB LED
#define LED_TASK_DELAY_MS 100  // LED task update rate

// LED color structure
typedef struct {
    uint8_t red;
    uint8_t green;
    uint8_t blue;
} led_color_t;

// LED command types
typedef enum {
    LED_CMD_SET_COLOR,
    LED_CMD_BLINK,
    LED_CMD_PULSE,
    LED_CMD_OFF
} led_command_type_t;

// LED message structure
typedef struct {
    led_command_type_t command;
    led_color_t color;
    uint16_t duration_ms;  // For blink/pulse effects
} led_message_t;

// Predefined colors
#define LED_COLOR_RED     {255, 0, 0}
#define LED_COLOR_GREEN   {0, 255, 0}
#define LED_COLOR_BLUE    {0, 0, 255}
#define LED_COLOR_YELLOW  {255, 255, 0}
#define LED_COLOR_CYAN    {0, 255, 255}
#define LED_COLOR_MAGENTA {255, 0, 255}
#define LED_COLOR_WHITE   {255, 255, 255}
#define LED_COLOR_OFF     {0, 0, 0}

// Global queue handle
extern QueueHandle_t led_queue;

// Function prototypes
void TaskLed(void *pvParameters);
void led_init(void);
void led_set_color(led_color_t color);
void led_send_command(led_command_type_t cmd, led_color_t color, uint16_t duration_ms);

#endif // LED_H
