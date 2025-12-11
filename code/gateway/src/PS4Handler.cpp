// PS4Handler.cpp
#include "PS4Handler.h"
#include <Arduino.h>
#include <Bluepad32.h>
#include "data_model.h"
#include "espnow_sender.h"

static ControllerPtr controllers[BP32_MAX_GAMEPADS];
CarCommand lastSentData[BP32_MAX_GAMEPADS];

bool PS4Handler::hasChanged(const CarCommand &a, const CarCommand &b)
{
    return a.rotation != b.rotation ||
           a.throttle != b.throttle ||
           a.horn != b.horn ||
           a.boost != b.boost ||
           a.force_stop != b.force_stop ||
           a.slow_mode != b.slow_mode;
}

void PS4Handler::onConnectedController(ControllerPtr ctl)
{
    Serial.printf("Controller connected: %s\n", ctl->getModelName().c_str());

    for (int i = 0; i < BP32_MAX_GAMEPADS; i++)
    {
        if (controllers[i] == nullptr)
        {
            controllers[i] = ctl;
            Serial.printf("Assigned to slot %d\n", i);
            
            switch(i) {
                case 0: // Player 1 - Green
                    ctl->setColorLED(0, 255, 0);
                    break;
                case 1: // Player 2 - Blue
                    ctl->setColorLED(0, 0, 255);
                    break;
                case 2: // Player 3 - Purple
                    ctl->setColorLED(128, 0, 128);
                    break;
                case 3: // Player 4 - Orange
                    ctl->setColorLED(255, 165, 0);
                    break;
            }
            
            break;
        }
    }
}

void PS4Handler::onDisconnectedController(ControllerPtr ctl)
{
    Serial.printf("Controller disconnected: %s\n", ctl->getModelName().c_str());

    for (int i = 0; i < BP32_MAX_GAMEPADS; i++)
    {
        if (controllers[i] == ctl)
        {
            controllers[i] = nullptr;
            Serial.printf("Cleared slot %d\n", i);
            break;
        }
    }
}

void PS4Handler::setup()
{
    Serial.println("Setting up PS4 handler...");

    // Clear controller slots
    for (int i = 0; i < BP32_MAX_GAMEPADS; i++)
    {
        controllers[i] = nullptr;
    }

    BP32.setup(&ps4.onConnectedController, &ps4.onDisconnectedController);
    BP32.enableNewBluetoothConnections(true);
    Serial.println("PS4 handler setup complete");
}

void PS4Handler::update()
{
    BP32.update();

    for (int i = 0; i < BP32_MAX_GAMEPADS; i++)
    {
        ControllerPtr gp = controllers[i];
        if (!gp || !gp->isConnected())
            continue;

        float joy_x = roundf((gp->axisX() / 512.0f) * 10) / 10;
        float joy_y = roundf((gp->axisY() / 512.0f) * 10) / 10;

        // De code maakt het verschil tussen gas en rem, zet dit om naar een waarde tussen –1.0 en +1.0, en rondt het af op één decimaal.
        float throttle = roundf(((gp->throttle() - gp->brake()) / 1023.0f) * 10) / 10;

        bool horn = gp->a();
        bool item = gp->x();

        // Serial.printf("P%d: lx=%f ly=%f thr=%f horn=%d item=%d\n",
        //               i + 1,
        //               joy_x,
        //               joy_y,
        //               throttle,
        //               horn,
        //               item);

        if (xSemaphoreTake(playerMutex, portMAX_DELAY) == pdTRUE)
        {
            player[i].controllerData.joystick_x = joy_x;
            player[i].controllerData.joystick_y = joy_y;
            player[i].controllerData.throttle = throttle;
            player[i].controllerData.horn = horn;
            player[i].controllerData.player_id = i;
            player[i].controllerData.item = item;
            xSemaphoreGive(playerMutex);
        }

    }
}
