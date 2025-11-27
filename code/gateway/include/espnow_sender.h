// espnow_sender.h
#pragma once

#include <stddef.h>
#include <stdint.h>
#include "data_model.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"


class EspnowSender
{
public:
    bool addEspNowPeer(const uint8_t address[6]);
    void setup();
    void sendControllerDataToPeer(size_t peerIndex, const KartControllerData& data, int i);
    void sendControllerDataToAll(const KartControllerData& data);

};

extern EspnowSender sender;
extern SemaphoreHandle_t playerMutex;
