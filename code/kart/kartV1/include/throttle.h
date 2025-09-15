#ifndef THROTTLE_H
#define THROTTLE_H

#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <esp_log.h>

void TaskThrottle(void *pvParameters);

#endif // THROTTLE_H
