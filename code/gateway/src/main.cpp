#include <Arduino.h>
#include "PS4Handler.h"
#include "espnow_sender.h"

void setup() {
    Serial.begin(115200);
    Serial.println("ESP32 PS4 to ESP-NOW");

    setupEspNowSender();
    setupPs4Handler();
}

void loop() {
    updatePs4Handler();
    delay(20);
}
