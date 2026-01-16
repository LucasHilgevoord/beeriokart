# Canbus

## Breadboard Prototype

<!-- TODO: Nick's baan -->
For the first prototype of the canbus installation, we used a breadboard where everything was connected. We discovered that for the canbus, we needed a 5v input but the output should be 3.3v. We solved this by using a logical level shifter that converts the signal output of 5v to 3.3v. For the power we used the esp32 to grant the 5v power to the level shifter and the raspberry pi for the 3.3v.

![BreadBoard-Canbus](../assets/construction/breadboard.png)

## Perfboard 

The canbus breadboard design was quite large and unorganized. Although it functioned perfectly fine for testing purposes we decided that for the product we would need something more robust so we decided to design a perfboard based design. This allowed us to reduce the footprint considerably. Allowing for future 3D prints to encapsulate all electric work.

![alt text](../assets/diagrams/perfboard_canbus.png)

| | |
|---|---|
| ![alt text](../assets/construction/perfboard_back.jpg) | ![alt text](../assets/construction/perfboard_front.jpg) |

## 3D Print Container
To house the perfboards and raspberry pi a CAD was made with 2 versions.

### Version 1
| | | |
|---|---|---|
|![alt text](../assets/construction/canbus_cad_v1_1.png)| ![alt text](../assets/construction/canbus_cad_v1_2.png) | ![alt text](../assets/construction/canbus_cad_v1_3.png)

Version 1 was quite large at around 180cm x 220cm. Although this design worked for holding the perfboard it wasted a lot of filament with it's size and it wasn't going to fit ontop of the holder of the beerio kart project beamer. 

### Version 2
| | | |
|---|---|---|
|![alt text](../assets/construction/canbus_cad_v2_1.png) |![alt text](../assets/construction/canbus_cad_v2_2.png) |![alt text](../assets/construction/canbus_cad_v2_3.png)

Version 2 was made a lot smaller by stacking the two perfboards ontop of each other. At around 120cm x 200cm the size now fit ontop of the beamer holder and it was a lot cheaper to print.