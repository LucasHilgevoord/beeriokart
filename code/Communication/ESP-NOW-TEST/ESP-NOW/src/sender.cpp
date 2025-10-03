
#include "EspNow.h"


void ESPNOW_SENDER::wifi_init(){
    // created with the use of the following examples:
    // - https://github.com/boarchuz/espnow_basic_example/blob/master/espnow_basic_slave/main/main.c
    // - https://github.com/espressif/esp-idf/blob/166269fb9338607aa9726ecc4ea2d1763de31f0e/examples/wifi/espnow/main/espnow_example_main.c
    esp_err_t ret = nvs_flash_init();
    if (ret == ESP_ERR_NVS_NO_FREE_PAGES || ret == ESP_ERR_NVS_NEW_VERSION_FOUND) {
        ESP_ERROR_CHECK( nvs_flash_erase() );
        ret = nvs_flash_init();
    }

    esp_netif_init();
    esp_event_loop_create_default();
    wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
    esp_wifi_init(&cfg);
    esp_wifi_set_mode(WIFI_MODE_STA);
    esp_wifi_start();
}

void ESPNOW_SENDER::setup_connection(const uint8_t *receiver_mac){

    esp_now_peer_info_t peerInfo = {
        channel: 0,
        encrypt: false,
    };
    memcpy(peerInfo.peer_addr, receiver_mac, ESP_NOW_ETH_ALEN);

    esp_now_add_peer(&peerInfo);
}

 esp_err_t ESPNOW_SENDER::send_message(const uint8_t *receiver_mac){

    ControllerData_T data = {
        id: 1,
        x_axis: 120.5f,
        y_axis: 10.0f,
        throttle: 30.5f,
        claxon: true,
    };

    esp_err_t err = esp_now_send(receiver_mac, (uint8_t*)&data, sizeof(data));
    if(err != ESP_OK)
    {
        printf("Send error: %d\n", err);
        return ESP_FAIL;
    }
    return ESP_OK;
}


extern "C" void app_main(void) {

    ESPNOW_SENDER esp;

/// MAC-ADDRESS : 10:51:DB:8E:85:E4 (Lucas ESP32)

    esp.wifi_init();
    // Initialize ESP-NOW
    esp_now_init();

    esp.setup_connection(RECEIVER_MAC);
    esp.setup_connection(RECEIVER_MAC1);

    while (true) {
        esp.send_message(RECEIVER_MAC);
        esp.send_message(RECEIVER_MAC1);
        vTaskDelay(pdMS_TO_TICKS(2000)); // 2s delay
    }
}
