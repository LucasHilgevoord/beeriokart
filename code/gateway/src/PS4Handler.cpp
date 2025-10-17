#include "PS4Handler.h"
#include <PS4Controller.h>
#include <Arduino.h>
#include "data_model.h"
#include "espnow_sender.h"

static ControllerData latestControllerData = {};

void notify() {
    latestControllerData.joystick_x = PS4.LStickX();
    latestControllerData.joystick_y = PS4.LStickY();
    latestControllerData.throttle = PS4.R2Value();
    latestControllerData.horn = PS4.Circle();
    latestControllerData.id = 1;
    latestControllerData.item = PS4.Cross();

    // debug prints
    Serial.print("LX: "); Serial.print(PS4.LStickX());
    Serial.print(" LY: "); Serial.print(PS4.LStickY());
    Serial.print(" RX: "); Serial.print(PS4.RStickX());
    Serial.print(" RY: "); Serial.print(PS4.RStickY());
    Serial.print(" | Buttons: ");
    if (PS4.Cross()) Serial.print("Cross ");
    if (PS4.Circle()) Serial.print("Circle ");
    if (PS4.Square()) Serial.print("Square ");
    if (PS4.Triangle()) Serial.print("Triangle ");
    if (PS4.Up()) Serial.print("Up ");
    if (PS4.Down()) Serial.print("Down ");
    if (PS4.Left()) Serial.print("Left ");
    if (PS4.Right()) Serial.print("Right ");
    Serial.println();

    // Send controller data immediately on event
    sendLatestControllerData();
}

ControllerData getLatestControllerData() {
    return latestControllerData;
}

void onConnect() {
    Serial.println("PS4 controller connected!");
}

void onDisConnect() {
    Serial.println("PS4 controller disconnected!");
}

void sendLatestControllerData() {
    ControllerData data = getLatestControllerData();
    sendControllerData(&data, sizeof(data));
}
