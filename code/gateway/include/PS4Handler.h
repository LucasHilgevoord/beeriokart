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
        void update();
        bool hasChanged(const KartCommand &a, const KartCommand &b);

        static void onConnectedController(ControllerPtr ctl);
        static void onDisconnectedController(ControllerPtr ctl);

    private:
        void updatePlayerController(ControllerPtr gp, int playerIndex);

};

extern PS4Handler ps4;
extern KartCommand lastSentData[MAX_PLAYERS];
extern SemaphoreHandle_t playerMutex;