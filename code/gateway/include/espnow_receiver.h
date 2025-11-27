#ifndef ESPNOW_RECEIVER_H
#define ESPNOW_RECEIVER_H

#include <stddef.h>
#include "data_model.h"



class EspnowReceiver
{
public:
    void setup();
    void onDataReceived(const void* data, size_t len);
    bool hasReceived;
    CarCommand receivedData;
    void printReceived();


};

extern EspnowReceiver receiver;






#endif
