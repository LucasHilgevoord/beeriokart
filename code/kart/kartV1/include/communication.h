#ifndef COMMUNICATION_H
#define COMMUNICATION_H

#include "esp_now.h"
#include "esp_log.h"
#include "esp_wifi.h"
#include <freertos/FreeRTOS.h>
#include <freertos/task.h>

void TaskCommunication(void *pvParameters);


#endif // COMMUNICATION_H
