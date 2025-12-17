// PS4Handler.cpp
#include "PS4Handler.h"
#include <Arduino.h>
#include <Bluepad32.h>
#include "data_model.h"
#include "espnow_sender.h"
#include "config.h"

static ControllerPtr controllers[MAX_PLAYERS];
KartCommand lastSentData[MAX_PLAYERS];

bool PS4Handler::hasChanged(const KartCommand &a, const KartCommand &b)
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
    for (int i = 0; i < MAX_PLAYERS; i++)
    {
        if (controllers[i] != nullptr || i >= MAX_PLAYERS)
            continue;

        PlayerColor playerColor = PLAYER_COLORS[i];
        if (sizeof(PLAYER_COLORS) / sizeof(PLAYER_COLORS[0]) <= i) {
            Serial.printf("No color defined for player %d, defaulting to white\n", i);
            playerColor = {255, 255, 255};
        }

        // Set the color of the controller
        Serial.printf("Setting controller LED to R:%d G:%d B:%d\n", playerColor.r, playerColor.g, playerColor.b);
        ctl->setColorLED(playerColor.r, playerColor.g, playerColor.b);

        controllers[i] = ctl;
        Serial.printf("Controler assigned to slot %d\n", i);
        break;
    }
}

void PS4Handler::onDisconnectedController(ControllerPtr ctl)
{
    Serial.printf("Controller disconnected: %s\n", ctl->getModelName().c_str());

    for (int i = 0; i < MAX_PLAYERS; i++)
    {
        if (BP32_MAX_GAMEPADS <= i) {
            Serial.println("Max controllers exceeded, cannot clear slot");
            break;
        }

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
    for (int i = 0; i < MAX_PLAYERS; i++)
    {
        if (BP32_MAX_GAMEPADS <= i) {
            Serial.println("Max controllers exceeded, cannot clear slot");
            break;
        }

        controllers[i] = nullptr;
    }

    BP32.setup(&ps4.onConnectedController, &ps4.onDisconnectedController);
    BP32.enableNewBluetoothConnections(true);
    Serial.println("PS4 handler setup complete");
}

void PS4Handler::updatePlayerController(ControllerPtr gp, int playerIndex) {
    float joy_x = roundf((gp->axisX() / 512.0f) * 10) / 10;
    float joy_y = roundf((gp->axisY() / 512.0f) * 10) / 10;

    // De code maakt het verschil tussen gas en rem, zet dit om naar een waarde tussen –1.0 en +1.0, en rondt het af op één decimaal.
    float throttle = roundf(((gp->throttle() - gp->brake()) / 1023.0f) * 10) / 10;
    bool horn = gp->a();
    bool item = gp->x();

    PS4ControllerData &data = player[playerIndex].controllerData;
    data.joystick_x = joy_x;
    data.joystick_y = joy_y;
    data.throttle = throttle;
    data.horn = horn;
    data.player_id = playerIndex;
    data.item = item;
}

void PS4Handler::update()
{
    BP32.update();

    for (int i = 0; i < MAX_PLAYERS; i++)
    {
        ControllerPtr gp = controllers[i];
        if (!gp || !gp->isConnected())
            continue;

        if (xSemaphoreTake(playerMutex, portMAX_DELAY) == pdTRUE)
        {
            updatePlayerController(gp, i);
            xSemaphoreGive(playerMutex);
        }
    }
}
