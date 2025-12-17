#include <Arduino.h>
#include "PS4Handler.h"
#include "espnow_sender.h"
#include "espnow_receiver.h"
#include "CanBus.h"
#include "data_model.h"
#include "config.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"

SemaphoreHandle_t playerMutex;
bool UseCanbus = true;
bool useSender = true;
bool useReceiver = false;

PS4ControllerData controllerData;
receiveControls canRecv;
sendControls canSender;
Players player[MAX_PLAYERS];
PS4Handler ps4;

void TaskPS4(void *pvParameters)
{
    while (true)
    {
        ps4.update();
        vTaskDelay(10 / portTICK_PERIOD_MS);    
    }
}


void TaskCanbusSend(void *pvParameters)
{
    while (true)
    {
        for (size_t i = 0; i < MAX_PLAYERS; i++)
        {
            can.sendMessage(i);
            vTaskDelay(10 / portTICK_PERIOD_MS);
            can.receiveMessage();

        }
    }
}


void TaskEspNow(void *pvParameters){
    while (true)
    {
        for (size_t i = 0; i < MAX_PLAYERS; i++)
        {
            if (NUM_PEERS <= i)
                break;

            sender.sendControllerDataToPeer(i, player[i].controllerData, i);
            vTaskDelay(10 / portTICK_PERIOD_MS);  
        }
    }
}

void setup()
{
    Serial.begin(115200);
    delay(1000);

    playerMutex = xSemaphoreCreateMutex();
    if (UseCanbus == true) {
        can.init();
        xTaskCreatePinnedToCore(TaskCanbusSend, "Task Canbus Send", 4096, NULL, 5, NULL, 0);
        Serial.println("CAN bus initialized");
    }

    // DEBUG
    if (useReceiver == true) { receiver.setup();}
    if (useSender == true) {
        sender.setup();
        ps4.setup();

        if (NUM_PEERS < MAX_PLAYERS) {
            Serial.println("Warning: Not enough peers for max players");
        }

        xTaskCreatePinnedToCore(TaskPS4, "Task PS4", 4096, NULL, 1, NULL, 1);
        Serial.println("PS4 handler initialized");

        xTaskCreatePinnedToCore(TaskEspNow, "Task ESPNow", 4096, NULL, 10, NULL, 1);
        Serial.println("ESP-NOW handler initialized");
    }
}

void loop()
{
    // DEBUG
    if (receiver.hasReceived == true) {
        receiver.hasReceived = false; 
        receiver.printReceived();
    }
    delay(10);
}
