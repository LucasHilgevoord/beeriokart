#include "communication.h"
#include "esp_now.h"
#include "esp_log.h"
#include "esp_wifi.h"
#include "nvs_flash.h"
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include "steering.h"
#include "throttle.h"
#include "led.h"
#include <string.h>
#include <stdlib.h>

static const char *TAG = "TaskCommunication";

// Global queue handles
QueueHandle_t comm_rx_queue = NULL;
QueueHandle_t comm_tx_queue = NULL;

// Current communication interface
static comm_interface_t current_interface = COMM_INTERFACE_SERIAL;

void comm_init_serial(void) {
    ESP_LOGI(TAG, "Serial communication ready (using console)");
}

void comm_init_espnow(void) {
    ESP_LOGI(TAG, "Initializing ESP-NOW...");
    
    // Initialize WiFi
    wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_wifi_init(&cfg));
    ESP_ERROR_CHECK(esp_wifi_set_storage(WIFI_STORAGE_RAM));
    ESP_ERROR_CHECK(esp_wifi_set_mode(ESPNOW_WIFI_MODE));
    ESP_ERROR_CHECK(esp_wifi_start());
    ESP_ERROR_CHECK(esp_wifi_set_channel(ESPNOW_CHANNEL, WIFI_SECOND_CHAN_NONE));

    // Initialize ESP-NOW
    ESP_ERROR_CHECK(esp_now_init());
    
    // Register receive callback
    ESP_ERROR_CHECK(esp_now_register_recv_cb(espnow_recv_cb));
    
    ESP_LOGI(TAG, "ESP-NOW initialized successfully");
    
    // Print MAC address
    uint8_t mac[6];
    esp_wifi_get_mac(ESPNOW_WIFI_IF, mac);
    ESP_LOGI(TAG, "ESP-NOW MAC: %02X:%02X:%02X:%02X:%02X:%02X", 
             mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);
}

void espnow_recv_cb(const esp_now_recv_info_t *recv_info, const uint8_t *data, int len) {
    ESP_LOGI(TAG, "ESP-NOW received %d bytes from %02X:%02X:%02X:%02X:%02X:%02X", 
             len, recv_info->src_addr[0], recv_info->src_addr[1], recv_info->src_addr[2],
             recv_info->src_addr[3], recv_info->src_addr[4], recv_info->src_addr[5]);
    
    if (len == sizeof(ControllerData_T)) {
        // Handle current format (24 bytes)
        ControllerData_T controller_data;
        memcpy(&controller_data, data, sizeof(ControllerData_T));
        
        ESP_LOGI(TAG, "Current format - ID:%d X:%.2f Y:%.2f T:%.2f Claxon:%s",
                 controller_data.id, controller_data.x_axis, controller_data.y_axis,
                 controller_data.throttle, controller_data.claxon ? "ON" : "OFF");
        
        comm_process_espnow_data(&controller_data);
        
    } else if (len == sizeof(LegacyControllerData_T)) {
        // Handle legacy format (15 bytes)
        LegacyControllerData_T legacy_data;
        memcpy(&legacy_data, data, sizeof(LegacyControllerData_T));
        
        ESP_LOGI(TAG, "Legacy format - ID:%d X:%.2f Y:%.2f T:%.2f Claxon:%s",
                 legacy_data.id, legacy_data.x_axis, legacy_data.y_axis,
                 legacy_data.throttle, legacy_data.claxon ? "ON" : "OFF");
        
        comm_process_legacy_espnow_data(&legacy_data);
        
    } else {
        ESP_LOGW(TAG, "Received unknown ESP-NOW data size: %d bytes", len);
        ESP_LOGW(TAG, "Expected sizes: %d (current) or %d (legacy)", 
                 sizeof(ControllerData_T), sizeof(LegacyControllerData_T));
        
        // Log raw data for debugging
        ESP_LOG_BUFFER_HEX(TAG, data, len);
    }
}

void comm_process_espnow_data(const ControllerData_T *controller_data) {
    // Convert X-axis to steering angle (-100.0 to 100.0 -> -90 to 90 degrees)
    int16_t steering_angle = (int16_t)(controller_data->x_axis * 0.9f); // Scale to max 90 degrees
    steering_send_command(steering_angle);
    
    // Convert Y-axis to throttle percentage
    int16_t throttle_percent = (int16_t)controller_data->y_axis;
    throttle_send_command(throttle_percent);
    
    // Handle claxon with LED indication
    if (controller_data->claxon) {
        led_color_t red = (led_color_t)LED_COLOR_RED;
        led_send_command(LED_CMD_BLINK, red, 100); // Blink red when claxon is pressed
    }
    
    // Change LED color based on throttle
    led_color_t led_color;
    if (controller_data->throttle > 50.0f) {
        led_color = (led_color_t)LED_COLOR_RED;    // High throttle = red
    } else if (controller_data->throttle > 20.0f) {
        led_color = (led_color_t)LED_COLOR_YELLOW; // Medium throttle = yellow
    } else if (controller_data->throttle > 0.0f) {
        led_color = (led_color_t)LED_COLOR_GREEN;  // Low throttle = green
    } else {
        led_color = (led_color_t)LED_COLOR_BLUE;   // No throttle = blue
    }
    led_send_command(LED_CMD_SET_COLOR, led_color, 0);
}

void comm_process_legacy_espnow_data(const LegacyControllerData_T *legacy_data) {
    // Convert legacy format to current format processing
    // Convert X-axis to steering angle (-100.0 to 100.0 -> -90 to 90 degrees)
    int16_t steering_angle = (int16_t)(legacy_data->x_axis * 0.9f); // Scale to max 90 degrees
    steering_send_command(steering_angle);
    
    // Convert Y-axis to throttle percentage
    int16_t throttle_percent = (int16_t)legacy_data->y_axis;
    throttle_send_command(throttle_percent);
    
    // Handle claxon with LED indication
    if (legacy_data->claxon) {
        led_color_t red = (led_color_t)LED_COLOR_RED;
        led_send_command(LED_CMD_BLINK, red, 100); // Blink red when claxon is pressed
    }
    
    // Change LED color based on throttle
    led_color_t led_color;
    if (legacy_data->throttle > 50.0f) {
        led_color = (led_color_t)LED_COLOR_RED;    // High throttle = red
    } else if (legacy_data->throttle > 20.0f) {
        led_color = (led_color_t)LED_COLOR_YELLOW; // Medium throttle = yellow
    } else if (legacy_data->throttle > 0.0f) {
        led_color = (led_color_t)LED_COLOR_GREEN;  // Low throttle = green
    } else {
        led_color = (led_color_t)LED_COLOR_BLUE;   // No throttle = blue
    }
    led_send_command(LED_CMD_SET_COLOR, led_color, 0);
}

void comm_set_interface(comm_interface_t interface) {
    current_interface = interface;
    ESP_LOGI(TAG, "Communication interface set to: %s", 
             interface == COMM_INTERFACE_SERIAL ? "Serial" : "ESP-NOW");
}

bool comm_parse_serial_command(const char *cmd, comm_message_t *msg) {
    // TODO: Implement command parsing
    return false;
}

void comm_send_message(message_type_t type, const uint8_t *data, uint8_t len) {
    // TODO: Implement message sending
}

static void comm_process_message(comm_message_t *msg) {
    switch (msg->type) {
        case MSG_TYPE_STEERING: {
            int16_t angle;
            memcpy(&angle, msg->data, sizeof(int16_t));
            steering_send_command(angle);
            ESP_LOGI(TAG, "Processing steering: %d degrees", angle);
            break;
        }
        
        case MSG_TYPE_THROTTLE: {
            int16_t throttle;
            memcpy(&throttle, msg->data, sizeof(int16_t));
            throttle_send_command(throttle);
            ESP_LOGI(TAG, "Processing throttle: %d%%", throttle);
            break;
        }
        
        case MSG_TYPE_LED: {
            led_color_t color = {
                .red = msg->data[0],
                .green = msg->data[1],
                .blue = msg->data[2]
            };
            led_send_command(LED_CMD_SET_COLOR, color, 0);
            ESP_LOGI(TAG, "Processing LED: R=%d G=%d B=%d", color.red, color.green, color.blue);
            break;
        }
        
        default:
            ESP_LOGW(TAG, "Unknown message type: %d", msg->type);
            break;
    }
}

void TaskCommunication(void *pvParameters) {
    ESP_LOGI(TAG, "Starting communication task");
    
    // Create message queues
    comm_rx_queue = xQueueCreate(COMM_QUEUE_SIZE, sizeof(comm_message_t));
    comm_tx_queue = xQueueCreate(COMM_QUEUE_SIZE, sizeof(comm_message_t));
    
    if (comm_rx_queue == NULL || comm_tx_queue == NULL) {
        ESP_LOGE(TAG, "Failed to create communication queues");
        vTaskDelete(NULL);
        return;
    }

    // Initialize ESP-NOW by default
    comm_init_espnow();
    comm_set_interface(COMM_INTERFACE_ESPNOW);
    
    while (1) {
        // Process received messages
        comm_message_t rx_msg;
        if (xQueueReceive(comm_rx_queue, &rx_msg, pdMS_TO_TICKS(COMM_TASK_DELAY_MS)) == pdTRUE) {
            comm_process_message(&rx_msg);
        }
        
        // Task delay to prevent CPU hogging
        vTaskDelay(pdMS_TO_TICKS(COMM_TASK_DELAY_MS));
    }
}
