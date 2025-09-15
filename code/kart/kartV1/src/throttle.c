#include "throttle.h"
static const char *TAG = "TaskThrottle";

void TaskThrottle(void *pvParameters) {
    while (1) {
        ESP_LOGI(TAG, "Throttle task running");
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
