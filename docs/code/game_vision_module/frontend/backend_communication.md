# Backend Communication

Communication between the main controller (backend) and the frontend is implemented with **Socket.IO**. The backend publishes **event-based messages** containing a payload, and the frontend only reacts on these messages.

## Socket.IO

The frontend connects using the Socket.IO client. Reconnection is enabled to recover from temporary network drops.

```ts
socket = io(`${SOCKET_URL}`, {
  transports: ['websocket'],
  autoConnect: false,
  reconnection: true,
  reconnectionAttempts: Infinity,
  reconnectionDelay: 500,
  reconnectionDelayMax: 5000,
  timeout: 10000,
});
```

On connection, the frontend registers itself so the backend can address it as a known client:
```ts
socket.on('connect', () => {
  socket?.emit(ClientEvent.register, { name: "Frontend" });
});
```

## Data format
Messages are sent in a `{ event, payload }` format. The backend sends Python-structured data, while the frontend normalizes payload keys to match TypeScript conventions (camelCase). This is done centrally at the socket boundary with the library `humps`.
```ts
socket.on("message", (raw: any) => {
  const normalized = {
    event: raw?.event,
    payload: humps.camelizeKeys(raw?.payload),
  } as Parameters<typeof onServerMessage>[0];

  onServerMessage(normalized);
});
```

## Events
All Socket.IO events are defined in a shared registry to prevent hardcoded strings spread across the codebase.
```ts
export const ServerEvent = {
  gameSetup: 'game:setup',
  gameSetupComplete: 'game:setupComplete',
  gameStart: 'game:start',
  gameUpdate: 'game:update',
  gameCountdown: 'game:startCountdown',
  gamePlayerFinished: 'game:playerFinished',
  gameAllPlayersFinished: 'game:allPlayersFinished',
  gameResetUI: 'game:gameResetUI',
  socketStatus: 'socket:status',
  socketHeartbeat: 'socket:heartbeat',
} as const;

export const ClientEvent = {
  register: 'register',
  gameRequestSetup: 'game:requestSetup',
  socketPong: 'socket:pong',
} as const;
```

Socket payloads are typed using `ServerEvents` / `ClientEvents` to keep the message contract explicit. It also defines what they expect as the payload.
```ts
export interface ServerEvents {
  [ServerEvent.gameSetup]: (payload: GameSetup) => void;
  [ServerEvent.gameUpdate]: (payload: GameUpdate) => void;
  [ServerEvent.socketStatus]: (payload: StatusMsg) => void;
  [ServerEvent.socketHeartbeat]: (serverTimeMs: number) => void;
  // ...
}
```

## Handlers
Incoming server messages are sent through a handler. This makes sure that all  the message routing is in one place and keeps the rest of the frontend independent of Socket.IO details.
```ts
export function onServerMessage(message: ServerMessage) {
  switch (message.event) {
    case ServerEvent.gameSetup: return onGameSetup(message.payload);
    case ServerEvent.gameUpdate: return onGameUpdate(message.payload);
    case ServerEvent.gameSetupComplete: return onSetupComplate();
    case ServerEvent.gameStart: return onGameStart();
    case ServerEvent.gameCountdown: return onGameCountdown();
    case ServerEvent.gamePlayerFinished: return onGamePlayerFinished(message.payload);
    case ServerEvent.gameAllPlayersFinished: return onGameAllPlayersFinished();
    case ServerEvent.gameResetUI: return onGameResetUI();
    // ...
    default:
      console.warn('[onServerMessage] Unhandled event:', message.event, message.payload);
  }
}
```

Handlers either update the frontend store or signals using the event bus, this way they don't need to know about anything in the system.
```ts
export function onGameUpdate(payload: GameUpdate) {
  updateGameState(payload);
}

export function onGameStart() {
  Bus.fire(Events.onGameStart);
}
```

## Example flow:
Backend to Frontend race update:

1. Backend emits: `{ event: 'game:update', payload: {...} }`
2. Frontend normalizes payload keys using `humps.camelizeKeys`
3. `onServerMessage` routes to `onGameUpdate(payload)`
4. `updateGameState(payload)` updates the frontend model and rendering reacts to state changes