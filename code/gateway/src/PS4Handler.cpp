#include "PS4Handler.h"
#include <PS4Controller.h>
#include <Arduino.h>

unsigned long lastTimeStamp = 0;

void notify() {
    int leftStickX = PS4.LStickX();
    int leftStickY = PS4.LStickY();
    int rightTrigger = PS4.R2Value();

    if (millis() - lastTimeStamp > 50) {
        Serial.print("Left Stick X: ");
        Serial.print(leftStickX);
        Serial.print(", Y: ");
        Serial.print(leftStickY);
        Serial.print(", Right Trigger: ");
        Serial.println(rightTrigger);
        lastTimeStamp = millis();
    }
}

void onConnect() {
    Serial.println("PS4 Controller Connected");
}

void onDisConnect() {
    Serial.println("PS4 Controller Disconnected");
}
