#ifndef COMMUNICATION_H
#define COMMUNICATION_H
#include "esp_now.h"
#include "esp_log.h"
#include "esp_wifi.h"
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <freertos/queue.h>
#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

// ESP-NOW data structure for controller input (updated to match gateway CarCommand format)
typedef struct {
    float rotation;    // Steering rotation value
    float throttle;    // Throttle value
    bool boost;        // Boost activation status
    bool horn;         // Horn activation status
    int player_id;      // ID of the player sending the command
    bool force_stop;   // Emergency stop flag
    bool slow_mode;   // Slow mode activation status
    uint8_t led_r;     // LED red channel (0-255)
    uint8_t led_g;     // LED green channel (0-255)
    uint8_t led_b;     // LED blue channel (0-255)
} CarCommand;

// Communication interface types (simplified: currently only ESP-NOW is used)
typedef enum {
    COMM_INTERFACE_ESPNOW
} comm_interface_t;

// Message types
typedef enum {
    MSG_TYPE_STEERING,
    MSG_TYPE_THROTTLE,
    MSG_TYPE_LED,
    MSG_TYPE_SYSTEM,
    MSG_TYPE_ESPNOW_DATA,
    MSG_TYPE_UNKNOWN
} message_type_t;

// Communication message structure
typedef struct {
    message_type_t type;
    uint8_t data[32];  // Payload data
    uint8_t data_len;
    uint32_t timestamp;
} comm_message_t;

// Message queue configuration
#define COMM_QUEUE_SIZE 20
#define COMM_TASK_DELAY_MS 10  // Communication task update rate

// ESP-NOW Configuration
#define ESPNOW_WIFI_MODE WIFI_MODE_STA
#define ESPNOW_WIFI_IF   WIFI_IF_STA
#define ESPNOW_CHANNEL   1

// Global queue handles
extern QueueHandle_t comm_rx_queue;  // Incoming messages
extern QueueHandle_t comm_tx_queue;  // Outgoing messages

// Function prototypes
void TaskCommunication(void *pvParameters);
void comm_init_espnow(void);
void comm_send_message(message_type_t type, const uint8_t *data, uint8_t len);
void comm_set_interface(comm_interface_t interface);

// ESP-NOW specific functions
void espnow_recv_cb(const esp_now_recv_info_t *recv_info, const uint8_t *data, int len);
void comm_process_espnow_data(const CarCommand *controller_data);

#ifdef __cplusplus
}
#endif

#endif // COMMUNICATION_H
