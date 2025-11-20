// PS4Handler.cpp
#include "PS4Handler.h"
#include <Arduino.h>
#include <Bluepad32.h>
#include "data_model.h"
#include "espnow_sender.h"

const size_t controllerToPeerMap[BP32_MAX_GAMEPADS] = {0, 1, 2};
static ControllerPtr controllers[BP32_MAX_GAMEPADS];

void onConnectedController(ControllerPtr ctl) {
    Serial.printf("Controller connected: %s\n", ctl->getModelName().c_str());

    for (int i = 0; i < BP32_MAX_GAMEPADS; i++) {
        if (controllers[i] == nullptr) {
            controllers[i] = ctl;
            Serial.printf("Assigned to slot %d\n", i);
            break;
        }
    }
}

void onDisconnectedController(ControllerPtr ctl) {
    Serial.printf("Controller disconnected: %s\n", ctl->getModelName().c_str());

    for (int i = 0; i < BP32_MAX_GAMEPADS; i++) {
        if (controllers[i] == ctl) {
            controllers[i] = nullptr;
            Serial.printf("Cleared slot %d\n", i);
            break;
        }
    }
}


void setupPs4Handler() {
    Serial.println("Setting up PS4 handler...");

    // Clear controller slots
    for (int i = 0; i < BP32_MAX_GAMEPADS; i++) {
        controllers[i] = nullptr;
    }

    BP32.setup(&onConnectedController, &onDisconnectedController);
    BP32.enableNewBluetoothConnections(true);
    Serial.println("PS4 handler setup complete");
}

void updatePs4Handler() {
    BP32.update();

    for (int i = 0; i < BP32_MAX_GAMEPADS; i++) {
        ControllerPtr gp = controllers[i];
        if (!gp || !gp->isConnected())
            continue;

        float joy_x = gp->axisX() / 512.0f;
        float joy_y = gp->axisY() / 512.0f;

        float throttle = gp->throttle() / 1023.0f;

        bool horn = gp->a();
        bool item = gp->x();

        Serial.printf("P%d: lx=%d ly=%d thr=%.2f horn=%d item=%d\n",
                      i + 1,
                      gp->axisX(),
                      gp->axisY(),
                      throttle,
                      horn,
                      item);

        KartControllerData data{};
        data.joystick_x = joy_x;
        data.joystick_y = joy_y;
        data.throttle   = throttle;
        data.horn       = horn;
        data.id         = i;
        data.item       = item;

        size_t peerIndex = controllerToPeerMap[i];
        sendControllerDataToPeer(peerIndex, data);
    }
}

