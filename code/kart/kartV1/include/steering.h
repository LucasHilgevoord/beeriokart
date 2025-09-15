#ifndef STEERING_H
#define STEERING_H

#include <freertos/FreeRTOS.h>
#include <freertos/task.h>
#include <esp_log.h>

void TaskSteering(void *pvParameters);

#endif // STEERING_H
