#include "main.h"

void app_main() {
    SystemInit();
    CreateTasks();
}

void SystemInit(void){
    // Initialize UART for logging
    ESP_LOGI(TAG, "UART initialized, system ready");
    uint8_t mac[6];
    esp_wifi_get_mac(WIFI_IF_STA, mac);
    ESP_LOGI(TAG, "MAC:%02X:%02X:%02X:%02X:%02X:%02X", mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);
}
void CreateTasks(void){
    xTaskCreate(TaskCommunication, "Communication Task", STACK_SIZE, NULL, 8, NULL);
    xTaskCreate(TaskThrottle, "Throttle Task", STACK_SIZE, NULL, 8, NULL);
    xTaskCreate(TaskSteering, "Steering Task", STACK_SIZE, NULL, 7, NULL);
    xTaskCreate(TaskRgbLed, "LED Task", STACK_SIZE, NULL, 1, NULL);
    xTaskCreate(TaskBatterymonitor, "Battery Task", STACK_SIZE, NULL, 1, NULL);
};