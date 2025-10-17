#ifndef ESPNOW_RECEIVER_H
#define ESPNOW_RECEIVER_H

#include <stddef.h>

void setupEspNowReceiver();
void onDataReceived(const void* data, size_t len);

#endif
