#include "espnow_sender.h"

#include <Arduino.h>
#include <esp_now.h>
#include <WiFi.h>
#include "data_model.h"
#include "PS4Handler.h"
#include "network_config.h"

EspnowSender sender;

CarCommand senderData;


bool EspnowSender::addEspNowPeer(const uint8_t address[6])
{
    esp_now_peer_info_t peerInfo = {};
    memcpy(peerInfo.peer_addr, address, 6);
    peerInfo.channel = NetworkConfig::CHANNEL;
    peerInfo.encrypt = NetworkConfig::ENCRYPT;

    return esp_now_add_peer(&peerInfo) == ESP_OK;
}

void EspnowSender::setup()
{
    WiFi.mode(WIFI_STA);

    if (esp_now_init() != ESP_OK)
    {
        Serial.println("Error initializing ESP-NOW!");
        return;
    }

    for (size_t i = 0; i < NetworkConfig::PEER_COUNT; ++i)
    {
        if (addEspNowPeer(NetworkConfig::PEER_ADDRESSES[i]))
        {
            Serial.printf("ESP-NOW peer %u added\n", (unsigned)i);
        }
        else
        {
            Serial.printf("Failed to add peer %u\n", (unsigned)i);
        }
    }
}

void EspnowSender::sendControllerDataToPeer(size_t peerIndex, const KartControllerData &data, int i)
{
    // Get canbus received config like if its boosting
    // Get ps4 controller data
    // Compute together to make sender data
    if (xSemaphoreTake(playerMutex, portMAX_DELAY) == pdTRUE)
    {


        float magnitude = sqrt(player[i].controllerData.joystick_x * player[i].controllerData.joystick_x + player[i].controllerData.joystick_y * player[i].controllerData.joystick_y);

        player[i].senderData.player_id = player[i].controllerData.player_id;
        float rotation = player[i].controllerData.joystick_x * magnitude;
        player[i].senderData.rotation = roundf(rotation * 100) / 100;


        if (player[i].senderData.rotation > 1){
            player[i].senderData.rotation = 1;
        }

        player[i].senderData.throttle = player[i].controllerData.throttle;
        player[i].senderData.horn = player[i].controllerData.horn;
        player[i].senderData.force_stop = player[i].canRecv.force_stop;
        player[i].senderData.slow_mode = player[i].canRecv.slow_mode;

        player[i].senderData.boost = player[i].canRecv.boost_active;
        
        if (!ps4.hasChanged(player[i].senderData, lastSentData[i]))
        {
            xSemaphoreGive(playerMutex);
            return;
        }

        lastSentData[i] = player[i].senderData;



        // Set LED color based on player ID (matching PS4 controller colors)
        switch(i) {
            case 0: // Player 1 - Green
                senderData.led_r = 0;
                senderData.led_g = 255;
                senderData.led_b = 0;
                break;
            case 1: // Player 2 - Blue
                senderData.led_r = 0;
                senderData.led_g = 0;
                senderData.led_b = 255;
                break;
            case 2: // Player 3 - Purple
                senderData.led_r = 128;
                senderData.led_g = 0;
                senderData.led_b = 128;
                break;
            case 3: // Player 4 - Orange
                senderData.led_r = 255;
                senderData.led_g = 165;
                senderData.led_b = 0;
                break;
            default:
                senderData.led_r = 255;
                senderData.led_g = 255;
                senderData.led_b = 255;
                break;
        }

        xSemaphoreGive(playerMutex);
    }

        Serial.printf("P%d: Rotation=%f thr=%.2f horn=%d boost=%d, force=%d, slowed=%d\n",
                    player[i].senderData.player_id,
                    player[i].senderData.rotation,
                    player[i].senderData.throttle,
                    player[i].senderData.horn,
                    player[i].senderData.boost,
                    player[i].senderData.force_stop,
                    player[i].senderData.slow_mode);

        if (peerIndex >= NetworkConfig::PEER_COUNT)
        {
            Serial.printf("sendControllerDataToPeer: invalid peerIndex %u\n", (unsigned)peerIndex);
            return;
        }

        esp_err_t result = esp_now_send(
            NetworkConfig::PEER_ADDRESSES[peerIndex],
            reinterpret_cast<const uint8_t *>(&player[i].senderData),
            sizeof(CarCommand));
        
        Serial.println("test1 Send");
        if (result != ESP_OK)
        {
            Serial.printf("ESP-NOW send failed to peer %u, err=%d\n", (unsigned)peerIndex, result);
        }
}

void EspnowSender::sendControllerDataToAll(const KartControllerData &data)
{
    for (size_t i = 0; i < NetworkConfig::PEER_COUNT; ++i)
    {
        // sendControllerDataToPeer(i, data);
    }
}
