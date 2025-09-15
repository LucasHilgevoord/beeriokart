#include "battery.h"
#include "esp_log.h"

static const char *TAG = "TaskBattery";

void TaskBattery(void *pvParameters) {
    while (1) {
        ESP_LOGI(TAG, "Battery task running");
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
