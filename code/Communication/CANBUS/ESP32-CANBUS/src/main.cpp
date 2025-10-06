#include "CanBus.h"

CanBus can;

bool CanBus::SPI_Init(void) {
    // This code is created following the library (https://github.com/Microver-Electronics/mcp2515-esp32-idf)
    printf("Hello from SPI_Init!\n\r");
	
	spi_bus_config_t bus_cfg = {};

	bus_cfg.miso_io_num = 12;
    bus_cfg.mosi_io_num=11;
    bus_cfg.sclk_io_num=14;
    bus_cfg.quadwp_io_num=-1;
    bus_cfg.quadhd_io_num=-1;
    bus_cfg.max_transfer_sz = 0;

    spi_device_interface_config_t devcfg = {};

    devcfg.clock_speed_hz = 1000000;  
    devcfg.mode = 0;                          
    devcfg.spics_io_num = 13;
    devcfg.queue_size = 1024;

	// Initialize SPI bus
	ret = spi_bus_initialize(SPI2_HOST, &bus_cfg, SPI_DMA_CH_AUTO);
	ESP_ERROR_CHECK(ret);

	// Add MCP2515 SPI device to the bus
	ret = spi_bus_add_device(SPI2_HOST, &devcfg, &MCP2515_Object->spi);
	ESP_ERROR_CHECK(ret);

	return true;
}

void CanBus::canInit(){
	MCP2515_init();
	can.SPI_Init();
	MCP2515_reset();
	MCP2515_setBitrate(CAN_500KBPS, MCP_8MHZ);
	MCP2515_setNormalMode();

}

void CanBus::sendMessage() {
    can_frame tx_frame = {};
    sendControls controls = {};

    controls.playerId = 1;
    controls.itemBtn = 0;

    tx_frame.can_id = 0x100 | CAN_EFF_FLAG;
    tx_frame.can_dlc = sizeof(controls);

    //Memcpy is used to convert my struct into the tx_frame.data, so that I can send my struct data
    memcpy(tx_frame.data, &controls, sizeof(controls));


    if (MCP2515_sendMessageAfterCtrlCheck(&tx_frame) != ERROR_OK) {
        ESP_LOGE("CAN", "Failed to send message!");
    } else {
        ESP_LOGI("CAN", "Sent: message");
    }
}

void CanBus::receiveMessage() {
    can_frame rx_frame;
    receiveControls recv;

if (MCP2515_readMessage(RXB0, &rx_frame) == ERROR_OK) {
    memcpy(&recv, rx_frame.data, sizeof(recv));
    printf("id: %d, forceStop: %d, boostActive: %d \n", recv.playerId, recv.forceStop, recv.boostActive);
}

}

extern "C" void app_main() {
    can.canInit();

    while (1) {
        can.sendMessage();
        vTaskDelay(pdMS_TO_TICKS(10));
        can.receiveMessage();
    }
}