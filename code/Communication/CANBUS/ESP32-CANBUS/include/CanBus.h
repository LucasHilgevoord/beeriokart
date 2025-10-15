#ifndef CANBUS_H
#define CANBUS_H

extern "C" {
#include <stdio.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"
#include "can.h"
#include "mcp2515.h"

#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "esp_intr_alloc.h"
#include "esp_log.h"
#include "esp_task_wdt.h"
}

#define TAG "CAN_MODULE"

CAN_FRAME_t can_frame_rx[1];
CAN_FRAME frame;

struct sendControls
{
    int playerId;
    bool itemBtn;
};

struct receiveControls
{
    int playerId;
    bool forceStop;
    bool boostActive;
};

class CanBus {
private:

public:

    esp_err_t ret;

    bool SPI_Init(void);
    void canInit();
    void sendMessage();
    void receiveMessage();

};

#endif