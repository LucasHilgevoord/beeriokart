#include "communication.h"
#include "esp_now.h"
#include "esp_log.h"
#include "esp_wifi.h"
#include "nvs_flash.h"
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

static const char *TAG = "TaskCommunication";


void TaskCommunication(void *pvParameters) {
    while (1) {
        ESP_LOGI(TAG, "Communication task running");
        vTaskDelay(pdMS_TO_TICKS(1000)); // Log every second
    }
}
