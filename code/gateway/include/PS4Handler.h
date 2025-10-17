#pragma once
#include "data_model.h"

void notify();
void onConnect();
void onDisConnect();
ControllerData getLatestControllerData();
void sendLatestControllerData();
