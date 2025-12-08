#ifndef CANBUS_H
#define CANBUS_H

extern "C" {
#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"
#include "can.h"
#include "mcp2515.h"
#include "data_model.h"
#include <cstring>

#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "esp_intr_alloc.h"
#include "esp_log.h"
#include "esp_task_wdt.h"

}

#define TAG "CAN_MODULE"

extern CAN_FRAME_t can_frame_rx[1];
extern CAN_FRAME frame;



class CanBus {
private:
    bool SPI_Init(void);
    bool currentBtn;
    bool lastBtnState[NUM_PLAYERS] = {false};


public:
    esp_err_t ret;


    void init();
    ERROR_t readMessage(can_frame &frame);
    void sendMessage(int i);
    void receiveMessage();
};

extern CanBus can;
extern SemaphoreHandle_t playerMutex;


#endif