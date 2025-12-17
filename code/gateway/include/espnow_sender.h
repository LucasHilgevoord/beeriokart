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
    void sendControllerDataToPeer(size_t peerIndex, const PS4ControllerData& data, int i);
    void sendControllerDataToAll(const PS4ControllerData& data);
private:
    double clamp(double v, double min, double max) { 
        if (v < min) return min;
        if (v > max) return max;
        return v;
    }
};

extern EspnowSender sender;
extern SemaphoreHandle_t playerMutex;
