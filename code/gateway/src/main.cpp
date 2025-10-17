#include <PS4Controller.h>
#include "PS4Handler.h"
#include "espnow_sender.h"
#include "espnow_receiver.h"
#include "data_model.h"
#include <WiFi.h>
#include <esp_bt_device.h>


extern void notify();
extern ControllerData getLatestControllerData();

void setup() {
    Serial.begin(115200);
    delay(1000);
    Serial.println("Enter mode: (s)ender or (r)eceiver");
    char mode = 0;
    while (mode != 's' && mode != 'r') {
        if (Serial.available()) {
            mode = Serial.read();
            mode = tolower(mode);
        }
    }
    Serial.print("Selected mode: ");
    Serial.println(mode);
    if (mode == 's') {
        WiFi.mode(WIFI_OFF);
        btStop();
        delay(100);
        PS4.attach(notify);
        PS4.attachOnConnect(onConnect);
        PS4.attachOnDisconnect(onDisConnect);
        PS4.begin();
        setupEspNowSender();
        Serial.println("Sender setup complete");
    } else if (mode == 'r') {
        WiFi.mode(WIFI_STA);
        WiFi.disconnect();
        delay(100);
        setupEspNowReceiver();
        Serial.println("Receiver setup complete");
    }
}

void loop() {
}