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

// Current communication interface (simplified to ESP-NOW)
static comm_interface_t current_interface = COMM_INTERFACE_ESPNOW;

void comm_init_espnow(void) {
    ESP_LOGI(TAG, "Initializing ESP-NOW...");
    
    // Initialize WiFi
    wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_wifi_init(&cfg));
    ESP_ERROR_CHECK(esp_wifi_set_storage(WIFI_STORAGE_RAM));
    ESP_ERROR_CHECK(esp_wifi_set_mode(ESPNOW_WIFI_MODE));
    ESP_ERROR_CHECK(esp_wifi_start());
    // DISABLE POWER SAVE to fix latency
    ESP_ERROR_CHECK(esp_wifi_set_ps(WIFI_PS_NONE));
    ESP_ERROR_CHECK(esp_wifi_set_channel(ESPNOW_CHANNEL, WIFI_SECOND_CHAN_NONE));

    // Initialize ESP-NOW
    ESP_ERROR_CHECK(esp_now_init());
    
    // Register receive callback
    ESP_ERROR_CHECK(esp_now_register_recv_cb(espnow_recv_cb));
    
    ESP_LOGI(TAG, "ESP-NOW initialized successfully");
    
    // Print MAC address
    uint8_t mac[6];
    esp_wifi_get_mac(ESPNOW_WIFI_IF, mac);
    ESP_LOGI(TAG, "=================================================");
    ESP_LOGI(TAG, "ESP-NOW MAC: %02X:%02X:%02X:%02X:%02X:%02X", 
             mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);
    ESP_LOGI(TAG, "=================================================");
}

void espnow_recv_cb(const esp_now_recv_info_t *recv_info, const uint8_t *data, int len) {
    // Logging disabled for performance (uncomment for debugging)
    /*
    ESP_LOGI(TAG, "ESP-NOW received %d bytes from %02X:%02X:%02X:%02X:%02X:%02X", 
             len, recv_info->src_addr[0], recv_info->src_addr[1], recv_info->src_addr[2],
             recv_info->src_addr[3], recv_info->src_addr[4], recv_info->src_addr[5]);
    */
    
    if (len == sizeof(CarCommand)) {
        // Handle current format
        CarCommand controller_data;
        memcpy(&controller_data, data, sizeof(CarCommand));

        // Only log every 50th packet to avoid flooding UART
        static int log_counter = 0;
        if (log_counter++ > 50) {
            ESP_LOGI(TAG, "Controller - LX:%.2f Thr:%.2f Horn:%d Boost:%d ForceStop:%d SlowMode:%d",
                   controller_data.rotation, controller_data.throttle, (int)controller_data.horn, (int)controller_data.boost, (int)controller_data.force_stop, (int)controller_data.slow_mode);
            log_counter = 0;
        }

        comm_process_espnow_data(&controller_data);
    } else {
        ESP_LOGW(TAG, "Received unknown ESP-NOW data size: %d bytes (expecting %d)", len, (int)sizeof(CarCommand));
        // ESP_LOG_BUFFER_HEX(TAG, data, len);
    }
}

void comm_process_espnow_data(const CarCommand *controller_data) {
    // Steering: rotation is already -1.0 to 1.0
    float joy_x_norm = controller_data->rotation;
    // Clamp just in case
    if (joy_x_norm > 1.0f) joy_x_norm = 1.0f;
    if (joy_x_norm < -1.0f) joy_x_norm = -1.0f;
    
    int16_t steering_angle = (int16_t)(joy_x_norm * STEERING_MAX_ANGLE); 
    steering_send_command(steering_angle);
    
    // Throttle: throttle is -1.0 to 1.0
    float throttle_val = controller_data->throttle;
    // Clamp
    if (throttle_val < -1.0f) throttle_val = -1.0f;
    if (throttle_val > 1.0f) throttle_val = 1.0f;

    int16_t throttle_percent = (int16_t)(throttle_val * 100.0f);
    throttle_send_command(throttle_percent);
    
    // Handle horn button as boost
    throttle_set_boost(controller_data->boost);
    throttle_set_force_stop(controller_data->force_stop);
    throttle_set_slow_mode(controller_data->slow_mode);
    
    // Update LED color to match PS4 controller
    led_set_color(controller_data->led_r, controller_data->led_g, controller_data->led_b);
}



void comm_set_interface(comm_interface_t interface) {
    current_interface = interface;
    ESP_LOGI(TAG, "Communication interface set to: ESPNOW");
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
            bool on = (msg->data[0] > 0 || msg->data[1] > 0 || msg->data[2] > 0);
            led_send_command(on ? LED_CMD_ON : LED_CMD_OFF, 0);
            ESP_LOGI(TAG, "Processing LED: %s", on ? "ON" : "OFF");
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
