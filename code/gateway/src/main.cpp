#include <PS4Controller.h>
#include "PS4Handler.h"

void setup() {
    Serial.begin(115200);
    PS4.attach(notify);
    PS4.attachOnConnect(onConnect);
    PS4.attachOnDisconnect(onDisConnect);
    PS4.begin();
    Serial.println("PS4 Controller Library Started");
}

void loop() {

}
