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

KartControllerData controllerData;
receiveControls canRecv;
sendControls canSender;
Players player[NUM_PLAYERS];

const size_t controllerToPeerMap[BP32_MAX_GAMEPADS] = {0, 1};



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
        for (size_t i = 0; i < NUM_PLAYERS; i++)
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
        for (size_t i = 0; i < NUM_PLAYERS; i++)
        {
            size_t peerIndex = controllerToPeerMap[i];

            sender.sendControllerDataToPeer(peerIndex, player[i].controllerData, i);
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
        // xTaskCreatePinnedToCore(TaskCanbusReceive, "Task Canbus Receive", 4096, NULL, 6, NULL, 0);
    }


    Serial.println("ESP32 PS4 to ESP-NOW");

    if (useReceiver == true) {
        // This is only used for debug purposes
        receiver.setup();

    }

    if (useSender == true) {
        sender.setup();
        ps4.setup();

        xTaskCreatePinnedToCore(TaskPS4, "Task PS4", 4096, NULL, 1, NULL, 1);
        xTaskCreatePinnedToCore(TaskEspNow, "Task ESPNow", 4096, NULL, 10, NULL, 1);
    }

}

void loop()
{
        //
        //This loop is only used for debug purposes
        //
        if (receiver.hasReceived == true) {
            receiver.hasReceived = false; 
            receiver.printReceived();
        }
        delay(10);
}
