#include "CanBus.h"

// This code is created following the library (https://github.com/Microver-Electronics/mcp2515-esp32-idf)

CanBus can;
CAN_FRAME_t can_frame_rx[1];
CAN_FRAME frame;


bool CanBus::SPI_Init(void)
{
    printf("Hello from SPI_Init!\n\r");

    spi_bus_config_t bus_cfg = {};

    bus_cfg.miso_io_num = 19;
    bus_cfg.mosi_io_num = 23;
    bus_cfg.sclk_io_num = 18;
    bus_cfg.quadwp_io_num = -1;
    bus_cfg.quadhd_io_num = -1;
    bus_cfg.max_transfer_sz = 0;

    spi_device_interface_config_t devcfg = {};

    devcfg.clock_speed_hz = 1000000;
    devcfg.mode = 0;
    devcfg.spics_io_num = 22;
    devcfg.queue_size = 1024;

    ret = spi_bus_initialize(SPI2_HOST, &bus_cfg, SPI_DMA_CH_AUTO);
    ESP_ERROR_CHECK(ret);

    ret = spi_bus_add_device(SPI2_HOST, &devcfg, &MCP2515_Object->spi);
    ESP_ERROR_CHECK(ret);

    return true;
}

void CanBus::init()
{
    MCP2515_init();
    can.SPI_Init();
    MCP2515_reset();
    MCP2515_setBitrate(CAN_500KBPS, MCP_8MHZ);
    MCP2515_setNormalMode();

}

void CanBus::sendMessage(int i)
{
    can_frame tx_frame = {};

    if (xSemaphoreTake(playerMutex, portMAX_DELAY) == pdTRUE)
    {
        player[i].canSender.playerId = player[i].controllerData.playerId;
        player[i].canSender.itemBtn = player[i].controllerData.item;
        currentBtn = player[i].canSender.itemBtn;

        xSemaphoreGive(playerMutex);
    }

    if (currentBtn != lastBtnState[i])
    {
        tx_frame.can_id = 0x100 | CAN_EFF_FLAG;
        tx_frame.can_dlc = sizeof(player[i].canSender);

        if (xSemaphoreTake(playerMutex, portMAX_DELAY) == pdTRUE)
        {
            memcpy(tx_frame.data, &player[i].canSender, sizeof(player[i].canSender));
            printf("itembtn:", player[i].canSender.itemBtn);
            if (MCP2515_sendMessageAfterCtrlCheck(&tx_frame) != ERROR_OK)
            {
                ESP_LOGE("CAN", "Failed to send message!");
            }
            else
            {
                ESP_LOGI("CAN", "Sent: message");
            }
        }

        xSemaphoreGive(playerMutex);
    }
    lastBtnState[i] = currentBtn;

}


void CanBus::receiveMessage(int i)
{
    can_frame rx_frame;

    if (MCP2515_readMessage(RXB0, &rx_frame) == ERROR_OK)
    {
        if (xSemaphoreTake(playerMutex, portMAX_DELAY) == pdTRUE)
        {
            memcpy(&player[i].canRecv, rx_frame.data, sizeof(player[i].canRecv));
            xSemaphoreGive(playerMutex);
        }
        printf("id: %d, forceStop: %d, boostActive: %d \n", player[i].canRecv.playerId, player[i].canRecv.forceStop, player[i].canRecv.boostActive);
    }
}

// void CanBus::interrupt_receiveMessage() {
//     can_frame rx1_frame;
//     if (irq & CANINTF_RX0IF)
//     {
//         if (MCP2515_readMessage(RXB0, &rx1_frame) == ERROR_OK) {
//             memcpy(&recv, rx1_frame.data, sizeof(recv));
//             printf("id: %d, forceStop: %d, boostActive: %d \n", recv.playerId, recv.forceStop, recv.boostActive);
//         }
//     }

// }
