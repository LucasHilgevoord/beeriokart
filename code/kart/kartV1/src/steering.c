#include "steering.h"
static const char *TAG = "TaskSteering";

void TaskSteering(void *pvParameters) {
    while (1) {
        ESP_LOGI(TAG, "Steering task running");
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
