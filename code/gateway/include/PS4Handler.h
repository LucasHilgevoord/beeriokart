// ps4_handler.h
#pragma once

#include <Arduino.h>
#include <Bluepad32.h>
#include "data_model.h"
#include "espnow_sender.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"


class PS4Handler {
    public:

        // Init Bluepad32 + internal state
        void setup();
        bool hasChanged(const KartControllerData &a, const KartControllerData &b);

        static void onConnectedController(ControllerPtr ctl);
        static void onDisconnectedController(ControllerPtr ctl);


        // Should be called regularly in loop()
        void update();

};

extern PS4Handler ps4;
extern KartControllerData lastSentData[BP32_MAX_GAMEPADS];
extern SemaphoreHandle_t playerMutex;