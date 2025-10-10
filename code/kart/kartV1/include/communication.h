#ifndef COMMUNICATION_H
#define COMMUNICATION_H

#include "esp_now.h"
#include "esp_log.h"
#include "esp_wifi.h"
#include "driver/uart.h"
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <freertos/queue.h>
#include <stdint.h>
#include <stdbool.h>

// ESP-NOW data structure for controller input (current format)
typedef struct {
    uint8_t id;
    float x_axis;       // Steering input (-100.0 to 100.0)
    float y_axis;       // Forward/backward input (-100.0 to 100.0)
    float throttle;     // Throttle percentage (0.0 to 100.0)
    bool claxon;        // Horn/claxon button
    uint32_t timestamp; // Message timestamp
} ControllerData_T;

// Legacy ESP-NOW data structure (15 bytes - common format)
typedef struct {
    uint8_t id;         // 1 byte
    float x_axis;       // 4 bytes
    float y_axis;       // 4 bytes
    float throttle;     // 4 bytes
    uint8_t claxon;     // 1 byte (instead of bool)
    uint8_t padding;    // 1 byte padding to align
} __attribute__((packed)) LegacyControllerData_T;

// Communication interface types
typedef enum {
    COMM_INTERFACE_SERIAL,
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

// UART Configuration
#define UART_PORT_NUM      UART_NUM_0
#define UART_BAUD_RATE     115200
#define UART_TX_PIN        UART_PIN_NO_CHANGE
#define UART_RX_PIN        UART_PIN_NO_CHANGE
#define UART_BUF_SIZE      1024

// Message queue configuration
#define COMM_QUEUE_SIZE 20
#define COMM_TASK_DELAY_MS 10  // Communication task update rate

// ESP-NOW Configuration
#define ESPNOW_WIFI_MODE WIFI_MODE_STA
#define ESPNOW_WIFI_IF   ESP_IF_WIFI_STA
#define ESPNOW_CHANNEL   1

// Global queue handles
extern QueueHandle_t comm_rx_queue;  // Incoming messages
extern QueueHandle_t comm_tx_queue;  // Outgoing messages

// Function prototypes
void TaskCommunication(void *pvParameters);
void comm_init_serial(void);
void comm_init_espnow(void);
void comm_send_message(message_type_t type, const uint8_t *data, uint8_t len);
bool comm_parse_serial_command(const char *cmd, comm_message_t *msg);
void comm_set_interface(comm_interface_t interface);

// ESP-NOW specific functions
void espnow_recv_cb(const esp_now_recv_info_t *recv_info, const uint8_t *data, int len);
void comm_process_espnow_data(const ControllerData_T *controller_data);
void comm_process_legacy_espnow_data(const LegacyControllerData_T *legacy_data);

#endif // COMMUNICATION_H
