#include "led.h"
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <esp_log.h>
#include "driver/gpio.h"

static const char *TAG = "TaskLed";

// Global queue handle (kept for compatibility but unused)
QueueHandle_t led_queue = NULL;

void led_init(void) {
    // Configure the LED GPIO
    gpio_reset_pin((gpio_num_t)LED_GPIO_PIN);
    gpio_set_direction((gpio_num_t)LED_GPIO_PIN, GPIO_MODE_OUTPUT);
    
    // Turn on the LED
    gpio_set_level((gpio_num_t)LED_GPIO_PIN, 1);
    
    ESP_LOGI(TAG, "LED initialized (Simple GPIO Mode)");
}

void led_send_command(led_command_type_t cmd, uint16_t duration_ms) {
    // Command ignored - LED is always on
}

void TaskLed(void *pvParameters) {
    ESP_LOGI(TAG, "Starting LED task (Simple GPIO Mode)");
    
    // Initialize LED system
    led_init();
    
    while (1) {
        // Ensure LED is on
        gpio_set_level((gpio_num_t)LED_GPIO_PIN, 1);
        
        // Task delay to prevent CPU hogging
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
