# Debug Options
<!-- Maybe add debug options of backend? -->
## Backend Debug Video Stream
The backend has a lot image processing operations. Without proper visualisation it can be hard to know what is happening. For this reason an endpoint is available in the `GameServer` class that shows a video feed. When debug mode is enabled in the `resources/game_config.json` file this endpoint is activated. To view this endpoint first make sure you are on the same network as the Pi then check the ip of your Rapsberry Pi by running:
```bash
ifconfig
```
This should return something like this:
```bash
eth0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 172.24.135.19  netmask 255.255.240.0  broadcast 172.24.143.255
        inet6 fe80::215:5dff:fe01:e04d  prefixlen 64  scopeid 0x20<link>
        ether 00:15:5d:01:e0:4d  txqueuelen 1000  (Ethernet)
        RX packets 5  bytes 310 (310.0 B)
        RX errors 0  dropped 0  overruns 0  frame 0
        TX packets 14  bytes 1012 (1.0 KB)
        TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0
```
Using the ip found go to the following in your browser `{ip:5000/video}`. It should display an image like this:
![video_stream](../../../assets/debug/video_stream.png)
For details on the video stream implementation, see [Video Stream Implementation](../backend/game_server.md).


## Frontend Debug Helper
The frontend has many situations it can be found in. For example starting the game results in the finish line being rendered the player cards being shown based on the amount of players received from the setup and many more interactions. The backend runs on a raspberry pi and the codebase only works in a Linux Environment. To make it easier to debug a helper was made in the frontend. This helper can act as a pseudo backend. It can fire events such as start countdown to show the rendering of the countdown or start the game completely and allow us to simulate a game using randomly generated positions using a 'fake' update gamestate.

## Available debug options
By pressing one of the following keys debug options can be triggered.

| Key | Action | Description |
|-----|--------|-------------|
| `M` | Toggle corner markers | Shows or hides corner aruco markers|
| `R` | Request backend setup | Sends a setup request to the backend. ⚠️ Known issue: crashes if triggered twice. |
| `D` | Send debug game state | Fires `onGameSetupDataFetched` with a predefined debug `GameState`, simulating backend setup data. |
| `Q` | Force start game | Fires both `onGameSetupComplete` and `onGameStart`. Press twice if needed to fully initialize the game. |
| `S` | Toggle splash screen | Shows or hides the splash screen without restarting the game. |
| `T` | Switch track | Cycles through available tracks and reloads the circuit layer. |
| `F` | Toggle FPS counter | Displays or hides an on-screen FPS counter rendered using PIXI. |
| `C` | Start countdown | Starts a 3-second countdown to preview countdown. |
| `U` | Fake game state update | Fires `onGameDataUpdated` with a randomly generated game state update to simulate live backend updates. Game must be started for this to work |
| `H` | Toggle checkpoints | Shows or hides circuit checkpoints for debugging track logic. |
| `O` | Finish / reset all players | Toggles all players between finished state shows finish in playercards and shows the 'Finish' animation |
