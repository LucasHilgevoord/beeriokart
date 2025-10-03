
#include "EspNow.h"

void ESPNOW_RECEIVER::receive_message(const esp_now_recv_info_t *recv_info, const uint8_t *data, int len){
    ControllerData_T receivedData;
    memcpy(&receivedData, data, sizeof(receivedData));

    const uint8_t *mac_addr = recv_info->src_addr;

    printf("Received data from %02X:%02X:%02X:%02X:%02X:%02X\n",
           mac_addr[0], mac_addr[1], mac_addr[2],
           mac_addr[3], mac_addr[4], mac_addr[5]);

    printf("ID: %d, X: %.2f, Y: %.2f, Throttle: %.2f, Claxon: %s\n",
           receivedData.id,
           receivedData.x_axis,
           receivedData.y_axis,
           receivedData.throttle,
           receivedData.claxon ? "ON" : "OFF");

}

void ESPNOW_RECEIVER::wifi_init(){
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

extern "C" void app_main(void) {

    ESPNOW_RECEIVER receiver;
    receiver.wifi_init();

    esp_now_init();
    esp_now_register_recv_cb(ESPNOW_RECEIVER::receive_message);
}
