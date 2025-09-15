#include "led.h"
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <esp_log.h>

static const char *TAG = "TaskLed";

void TaskLed(void *pvParameters) {
    while (1) {
        ESP_LOGI(TAG, "RGB LED task running");
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
