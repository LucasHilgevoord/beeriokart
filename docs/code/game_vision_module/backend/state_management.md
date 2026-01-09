# State management
The game was divided into several states, each responsible for a specific phase of the game. 

- **Initialization State**,
<br> This state was responsible for initializing all required systems such as the camera, CANBus, audio manager and game server.
- **Setup State**,
<br> In this state, the game config was created. Players, tracks, laps, and items are set up, checkpoints are built, and the track observer and item manager are initialized. Once everything is ready, the setup data gets sent to the frontend so we can visualize everything for the players.
- **Pre-Race State**,
<br> This state prepares the race start. Player karts are forced to stop so that they can't race before the race actually starts. The so-to-speak game master has to start the race via the console, then the countdown starts. This is done through audio and a signal gets sent to the frontend to display the numbers. 
- **Racing State**,
<br> This is where the core logic of the game loop happens. In this state, kart positions are updated (either through the camera system or the simulator), race logic is processed, items are handled, and game updates are sent to the frontend.
- **Post-Race State**,
<br> This state is small and currently only handles the end of the race, where the game master can either restart the race or return to the setup phase. Eventually, it could include some more, like leaderboard showings, etc.

By separating the game into these states, each part of the game could focus on one task, which made the system easier to debug and extend.

![game loop](/../assets/diagrams/game_loop.png)