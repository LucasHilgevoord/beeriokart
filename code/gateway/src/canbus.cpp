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
    devcfg.queue_size = 5;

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
        player[i].canSender.player_id = player[i].controllerData.player_id;
        player[i].canSender.item_btn = player[i].controllerData.item;
        currentBtn = player[i].canSender.item_btn;

        xSemaphoreGive(playerMutex);
    }

    if (currentBtn != lastBtnState[i])
    {
        tx_frame.can_id = 0x100 | CAN_EFF_FLAG;
        tx_frame.can_dlc = sizeof(player[i].canSender);

        if (xSemaphoreTake(playerMutex, portMAX_DELAY) == pdTRUE)
        {
            if (player[i].canSender.player_id <= MAX_PLAYERS){
                memcpy(tx_frame.data, &player[i].canSender, sizeof(player[i].canSender));
                printf("playerId: %d\n", player[i].canSender.player_id);
                printf("itembtn: %d\n", player[i].canSender.item_btn);
                if (MCP2515_sendMessageAfterCtrlCheck(&tx_frame) != ERROR_OK)
                {
                    ESP_LOGE("CAN", "Failed to send message!");
                }
                else
                {
                    ESP_LOGI("CAN", "Sent: message");
                }
            }
        }

        xSemaphoreGive(playerMutex);
    }
    lastBtnState[i] = currentBtn;
}

ERROR_t CanBus::readMessage(can_frame &frame)
{
    ERROR_t rc;
    uint8_t stat = MCP2515_getStatus();

    if ( stat & STAT_RX0IF ) {
        rc = MCP2515_readMessage(RXB0, &frame);
    } else if ( stat & STAT_RX1IF ) {
        rc = MCP2515_readMessage(RXB1, &frame);
    } else {
        rc = ERROR_NOMSG;
    }

    return rc;
}

void CanBus::receiveMessage()
{
    can_frame rx_frame;

    if (readMessage(rx_frame) == ERROR_OK)
    {
        if (rx_frame.can_dlc < 2)
        {
            printf("Frame too short: dlc=%d\n", rx_frame.can_dlc);
            return;
        }

        int message_type_id = rx_frame.data[0];
        MessageType msgType = static_cast<MessageType>(message_type_id);

        switch (msgType)
        {
        case CONNECT:
        {
            printf("Received CONNECT message\n");
            break;
        } 
        case CONTROLS:
        {
            if (rx_frame.can_dlc < 4)
            {
                printf("CONTROLS frame too short\n");
                break;
            }

            receiveControls controls{
                .player_id = rx_frame.data[1],
                .force_stop = rx_frame.data[2],
                .boost_active = rx_frame.data[3],
                .slow_mode = rx_frame.data[4]
            };

            int idx = controls.player_id;
            if (idx < 0 || idx >= MAX_PLAYERS)
            {
                printf("Invalid player id in CONTROLS: %d\n", idx);
                break;
            }

            if (xSemaphoreTake(playerMutex, portMAX_DELAY) == pdTRUE)
            {
                player[idx].canRecv = controls;
                xSemaphoreGive(playerMutex);
            }

            printf("id: %d, force_stop: %d, boost_active: %d, is_slowed: %d\n", controls.player_id, controls.force_stop, controls.boost_active, controls.slow_mode);
            break;
        }

        default:
            printf("Unknown message type received: %d\n", message_type_id);
            break;
        }
    }
}
