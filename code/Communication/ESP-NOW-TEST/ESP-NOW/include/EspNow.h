#ifndef ESPNOW_MINIMAL_H
#define ESPNOW_MINIMAL_H

#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <time.h>
#include <assert.h>
#include "nvs_flash.h"
#include "esp_now.h"
#include "esp_log.h"
#include "esp_err.h"
#include "esp_wifi.h"
#include "esp_random.h"
#include "esp_event.h"
#include "esp_netif.h"
#include "esp_mac.h"
#include "esp_crc.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/semphr.h"
#include "freertos/timers.h"


// These structs are provided as example code from the Espressif ESP IDF - ESP NOW library
#define ESPNOW_WIFI_MODE WIFI_MODE_STA
#define ESPNOW_WIFI_IF   ESP_IF_WIFI_STA

static const uint8_t RECEIVER_MAC[ESP_NOW_ETH_ALEN] = {0x7C,0xDF,0xA1,0xF2,0xFD,0x6C};
static const uint8_t RECEIVER_MAC1[ESP_NOW_ETH_ALEN] = {0x34,0x85,0x18,0x4A,0x0E,0x80};

typedef struct __attribute__((packed)) {
    uint16_t id;
    float x_axis;
    float y_axis;
    float throttle;
    uint8_t claxon;
} ControllerData_T;


class ESPNOW_SENDER
{
private:
    /* data */
public:    
    void wifi_init();
    void setup_connection(const uint8_t *receiver_mac);
    esp_err_t send_message(const uint8_t *receiver_mac);
};

class ESPNOW_RECEIVER
{
private:

public:    
    void wifi_init();
    static void receive_message(const esp_now_recv_info_t *recv_info, const uint8_t *data, int len);

};

#endif // ESPNOW_MINIMAL_H
