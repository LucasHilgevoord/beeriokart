import type { GameSetupDTO, GameUpdateDTO, StatusMsg, SendPong, GameTriggerDTO } from './dtos';

export const ServerEvent = {
    gameSetup: 'game:setup',
    gameSetupComplete: 'game:setupComplete',
    gameStart: 'game:start',
    gameUpdate: 'game:update',
    gameTrigger: 'game:trigger',
    socketStatus: 'socket:status',
    socketHeartbeat: 'socket:heartbeat',
} as const;

export const ClientEvent = {
    gameRequestSetup: 'game:requestSetup',
    socketPong: 'socket:pong',
} as const;

export interface ServerEvents {
    [ServerEvent.gameSetup]: (payload: GameSetupDTO) => void;
    [ServerEvent.gameSetupComplete]: () => void;
    [ServerEvent.gameStart]: () => void;
    [ServerEvent.gameUpdate]: (payload: GameUpdateDTO) => void;
    [ServerEvent.gameTrigger]: (payload: GameTriggerDTO[]) => void;
    [ServerEvent.socketStatus]: (payload: StatusMsg) => void;
    [ServerEvent.socketHeartbeat]: (serverTimeMs: number) => void;
}

export interface ClientEvents {
    [ClientEvent.gameRequestSetup]: () => void;
    [ClientEvent.socketPong]?: (data: SendPong) => void;
}
