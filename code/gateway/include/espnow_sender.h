// espnow_sender.h
#pragma once

#include <stddef.h>
#include <stdint.h>
#include "data_model.h"

void setupEspNowSender();
void sendControllerDataToPeer(size_t peerIndex, const KartControllerData& data);
void sendControllerDataToAll(const KartControllerData& data);
