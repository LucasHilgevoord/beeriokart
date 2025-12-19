#ifndef MAIN_H
#define MAIN_H

#ifdef __cplusplus
extern "C" {
#endif

// Include standard libraries
#include <stdint.h>
#include <esp_log.h>

// Include esp_wifi for MAC address retrieval
#include "esp_wifi.h"

// Include FreeRTOS headers (ESP-IDF style)
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

// Include task headers
#include "communication.h"
#include "throttle.h"
#include "steering.h"
#include "led.h"

#define STACK_SIZE 4095
// Task priorities
#define TASK_BATTERY_PRIORITY 1
#define TASK_LED_PRIORITY 1
#define TASK_STEERING_PRIORITY 7
#define TASK_THROTTLE_PRIORITY 8
#define TASK_COMMUNICATION_PRIORITY 9
#define TAG "MAIN"

// Function prototypes
void SystemInit(void);          // System initialization
void CreateTasks(void);         // Function to create tasks

#ifdef __cplusplus
}
#endif

#endif // MAIN_H