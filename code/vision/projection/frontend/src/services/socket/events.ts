import type { GameSetupDTO, GameUpdateDTO, StatusMsg, SendPong, GameTriggerDTO } from './dtos';
export type ServerMessage = {
  [K in keyof ServerEvents]: {
    event: K;
    payload: Parameters<ServerEvents[K]>[0];
  };
}[keyof ServerEvents];

// Events you receive from the server
export const ServerEvent = {
    gameSetup: 'game:setup',
    gameSetupComplete: 'game:setupComplete',
    gameStart: 'game:start',
    gameUpdate: 'game:update',
    gameTrigger: 'game:trigger',
    socketStatus: 'socket:status',
    socketHeartbeat: 'socket:heartbeat',

    binary: 'binary',
} as const;

// Events you send to the server
export const ClientEvent = {
    register: 'register',
    gameRequestSetup: 'game:requestSetup',
    socketPong: 'socket:pong',
} as const;

export interface ServerEvents {
    message: (payload: ServerMessage) => void;
    [ServerEvent.gameSetup]: (payload: GameSetupDTO) => void;
    [ServerEvent.gameSetupComplete]: () => void;
    [ServerEvent.gameStart]: () => void;
    [ServerEvent.gameUpdate]: (payload: GameUpdateDTO) => void;
    [ServerEvent.gameTrigger]: (payload: GameTriggerDTO[]) => void;
    [ServerEvent.socketStatus]: (payload: StatusMsg) => void;
    [ServerEvent.socketHeartbeat]: (serverTimeMs: number) => void;

    [ServerEvent.binary]: (data: ArrayBuffer) => void;
}

export interface ClientEvents {
    [ClientEvent.register]: (data: {name: string}) => void;
    [ClientEvent.gameRequestSetup]: () => void;
    [ClientEvent.socketPong]?: (data: SendPong) => void;
}
