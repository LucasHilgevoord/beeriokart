# Game Flow
This section describes the complete frontend game flow, with `game.ts` acting as the coordinator between the frontend systems. The backend determines *what* happens, while the frontend determines *how it is shown*.

## Central Role of `game.ts`
The `Game` class is the main entry point of the frontend application. It is responsible for:

- Initializing rendering and layout
- Establishing backend communication
- Managing high-level frontend states
- Coordinating game state updates, object updates, and UI flow

`game.ts` does not implement game logic itself. Instead, it reacts to backend messages and orchestrates the correct frontend response.

## Initial Startup and Splash State
When the frontend starts, the following happens

* PIXI is initialized
* Layers are created
* No game objects exist yet
* The splash / waiting screen is visible

The splashscreen remains active until a valid game setup is received from the backend.

![Beeriokart logo](../../../assets/beerio-kart-logo.png)

## Backend Connection and Registration
After initialization, the frontend establishes a Socket.IO connection to the backend. Once connected, it registers itself as a known client.

```ts
socket.on('connect', () => {
  socket.emit(ClientEvent.register, { name: 'Frontend' });
});
```

From this moment on, the backend controls the flow by sending events (Or we can use the debugHelper to show/test features)

## Receiving Game Setup
The first critical message is the **game setup** event. This contains:

* Track configuration
* Player data
* Initial itembox and item state
* Lap count and race parameters

```ts
case ServerEvent.gameSetup:
  return onGameSetup(message.payload);
```

When this event is received:

1. The splash screen is hidden
2. The frontend game state store is initialized
3. The circuit layer loads the track SVG
4. Game objects are created via the `ObjectService`

```ts
this.objectService.setupFromGameState(gameState);
```

At this point, the frontend transitions from **Splash State to Setup State**.

## Setup Complete and Pre-Race Phase
Once the backend signals that setup is complete, the frontend prepares for the race start.

```ts
case ServerEvent.gameSetupComplete:
  Bus.fire(Events.onGameSetupComplete);
```

Typical actions during this phase:

* Player UI elements become visible
* Karts are shown at their start positions
* Countdown UI is prepared

The actual countdown is triggered by a backend event.

![Countdown](../../../assets/frontend/countdown.png)

## Race Start and Active Gameplay
When the backend sends the game start event, the frontend enters the **Racing State**.

```ts
case ServerEvent.gameStart:
  Bus.fire(Events.onGameStart);
```

From this point onward:

* The backend sends frequent `game:update` messages
* Each update represents the current game state

![Gameplay](../../../assets/frontend/debug.png)

## Processing Game Updates
Game updates are handled in three steps:

### 1. Update Game State Store

```ts
gameStateStore.update(payload);
```

The store mirrors backend state and holds:

* Player positions
* Active items
* Itembox states
* Lap and placement information

This payload is not always filled with all objects, these are only objects which require updates.

### 2. Synchronize Game Objects

```ts
this.objectService.updateObjects(payload);
```

Each `GameObjectCollection` that needs to update performs a `sync()`:

* Removed objects are destroyed
* Existing objects are updated
* New objects are created

### 3. Update Rendering
Objects update their Pixi containers based on new data:

```ts
public update(data: KartData) {
  this.setPosition(data.position);
  this.drawKart(data);
}
```

## Discrete Game Events
Certain backend messages represent **state changes**, not continuous updates:

* Player finished
* All players finished
* UI reset

These are forwarded to the EventBus and trigger other logic somewhere else.

## Race End and Post-Race State

When all players have finished, the backend sends a final event:
```ts
case ServerEvent.gameAllPlayersFinished:
  Bus.fire(Events.onAllPlayersFinished);
```

The frontend transitions to the **Post-Race State**:

* Movement updates stop
* 'FINISH' animation is shown

No game objects are destroyed yet, the backend decides when a reset occurs.
![Finish](../../../assets/frontend/finish.png)

## Reset and New Game Cycle

When a reset event is received:

* UI state is cleared
* Game objects are removed
* The frontend returns to the Splash / Waiting State

The full cycle can then start again.