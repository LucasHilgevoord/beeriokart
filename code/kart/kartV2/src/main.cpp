// Converted from main.c to C++ (main.cpp)
#include "main.h"
#include "nvs_flash.h"
#include "esp_mac.h"

// Hardware test task - SIMPLIFIED and faster
void TaskHardwareTest(void *pvParameters) {
    /*
    ESP_LOGI(TAG, "Starting hardware test sequence...");
    
    // Wait for all systems to initialize
    vTaskDelay(pdMS_TO_TICKS(1000));

    // Quick LED test
    led_send_command(LED_CMD_ON, 0);
    ESP_LOGI(TAG, "LED should be ON now");
    vTaskDelay(pdMS_TO_TICKS(100));

    // Quick servo test - center only
    ESP_LOGI(TAG, "Testing servo center position...");
    steering_send_command(0);
    vTaskDelay(pdMS_TO_TICKS(100));
    
    ESP_LOGI(TAG, "Testing servo left...");
    steering_send_command(-12);
    vTaskDelay(pdMS_TO_TICKS(100));

    ESP_LOGI(TAG, "Testing servo right...");
    steering_send_command(12);
    vTaskDelay(pdMS_TO_TICKS(100));

    ESP_LOGI(TAG, "Returning servo to center...");
    steering_send_command(0);
    vTaskDelay(pdMS_TO_TICKS(100));

    // Quick motor test - reduced time
    ESP_LOGI(TAG, "Testing motor...");
    led_send_command(LED_CMD_ON, 0);

    // Test forward at 50% first (safer)
    ESP_LOGI(TAG, "Motor test: 50%% throttle");
    throttle_send_command(100);
    vTaskDelay(pdMS_TO_TICKS(600));
    
    // Stop motor
    ESP_LOGI(TAG, "Motor test: STOP");
    throttle_send_command(0);
    vTaskDelay(pdMS_TO_TICKS(300));

    // Ready indicator
    led_send_command(LED_CMD_ON, 0);

    ESP_LOGI(TAG, "Hardware test complete - System ready!");
    ESP_LOGI(TAG, "ESP-NOW ready for wireless control");
    ESP_LOGI(TAG, "");
    ESP_LOGI(TAG, "=== HARDWARE CHECK ===");
    ESP_LOGI(TAG, "Motor: GPIO10(AIN1) GPIO11(AIN2) GPIO8(EEP)");
    ESP_LOGI(TAG, "Servo: GPIO13");
    ESP_LOGI(TAG, "LED: GPIO48");
    ESP_LOGI(TAG, "");
    ESP_LOGI(TAG, "If motor didn't move:");
    ESP_LOGI(TAG, "1. Check DRV8833 is powered (battery connected)");
    ESP_LOGI(TAG, "2. Check motor is connected to M1 outputs");
    ESP_LOGI(TAG, "3. Check GPIO wiring: 8,10,11 → EEP,AIN1,AIN2");
    ESP_LOGI(TAG, "");
    ESP_LOGI(TAG, "If servo didn't move:");
    ESP_LOGI(TAG, "1. Check servo is powered (battery 3.7-4.2V)");
    ESP_LOGI(TAG, "2. Check signal wire connected to GPIO13");
    */
    
    // Delete this task after completion
    vTaskDelete(NULL);
}

extern "C" void app_main()
{
    // Initialize NVS (required for WiFi)
    esp_err_t ret = nvs_flash_init();
    if (ret == ESP_ERR_NVS_NO_FREE_PAGES || ret == ESP_ERR_NVS_NEW_VERSION_FOUND)
    {
        ESP_ERROR_CHECK(nvs_flash_erase());
        ret = nvs_flash_init();
    }
    ESP_ERROR_CHECK(ret);

    SystemInit();
    CreateTasks();
}

void SystemInit(void)
{
    ESP_LOGI(TAG, "===========================================");
    ESP_LOGI(TAG, "System initializing...");
    ESP_LOGI(TAG, "===========================================");

    // Small delay to let UART settle
    vTaskDelay(pdMS_TO_TICKS(100));

    uint8_t mac[6];
    esp_read_mac(mac, ESP_MAC_WIFI_STA);
    ESP_LOGI(TAG, "MAC:%02X:%02X:%02X:%02X:%02X:%02X", mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);
    ESP_LOGI(TAG, "System ready - starting tasks...");
}

void CreateTasks(void)
{
    ESP_LOGI(TAG, "Creating tasks...");
    
    // Create all tasks with proper priorities
    xTaskCreatePinnedToCore(TaskLed, "LED", STACK_SIZE, NULL, TASK_LED_PRIORITY, NULL, 0);
    vTaskDelay(pdMS_TO_TICKS(20));

    xTaskCreatePinnedToCore(TaskSteering, "Steering", STACK_SIZE, NULL, TASK_STEERING_PRIORITY, NULL, 0);
    vTaskDelay(pdMS_TO_TICKS(20));

    xTaskCreatePinnedToCore(TaskThrottle, "Throttle", STACK_SIZE, NULL, TASK_THROTTLE_PRIORITY, NULL, 1);
    vTaskDelay(pdMS_TO_TICKS(20));

    // Start communication task - ESP-NOW (high priority, pinned to core 1)
    xTaskCreatePinnedToCore(TaskCommunication, "Communication", STACK_SIZE, NULL, TASK_COMMUNICATION_PRIORITY, NULL, 1);
    vTaskDelay(pdMS_TO_TICKS(20));
    
    // Start hardware test task (low priority, core 0) 
    // xTaskCreatePinnedToCore(TaskHardwareTest, "HW Test", STACK_SIZE, NULL, 1, NULL, 0);
    ESP_LOGI(TAG, "All tasks created successfully");
}

// Add a simple loop to keep the main task alive (though app_main returning is usually fine in IDF)
// But sometimes returning from app_main can cause issues if tasks aren't pinned correctly
// Let's just delete the main task explicitly to be safe
// vTaskDelete(NULL); // This is implicit in app_main return usually
