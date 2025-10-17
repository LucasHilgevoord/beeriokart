#ifndef ESPNOW_SENDER_H
#define ESPNOW_SENDER_H

#include <stddef.h>

void setupEspNowSender();
void sendControllerData(const void* data, size_t len);

#endif
