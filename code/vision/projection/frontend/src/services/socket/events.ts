import { GameTrigger } from '../../models/game_triggers/gameTrigger';
import { GameSetup } from '../../models/game_updates/gameSetup';
import { GameUpdate } from '../../models/game_updates/gameUpdate';
import type {StatusMsg, SendPong } from './types';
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
    gameCountdown: 'game:startCountdown',
    socketStatus: 'socket:status',
    socketHeartbeat: 'socket:heartbeat',
} as const;

// Events you send to the server
export const ClientEvent = {
    register: 'register',
    gameRequestSetup: 'game:requestSetup',
    socketPong: 'socket:pong',
} as const;

export interface ServerEvents {
    message: (payload: ServerMessage) => void;
    [ServerEvent.gameSetup]: (payload: GameSetup) => void;
    [ServerEvent.gameSetupComplete]: () => void;
    [ServerEvent.gameStart]: () => void;
    [ServerEvent.gameUpdate]: (payload: GameUpdate) => void;
    [ServerEvent.gameTrigger]: (payload: GameTrigger[]) => void;
    [ServerEvent.socketStatus]: (payload: StatusMsg) => void;
    [ServerEvent.socketHeartbeat]: (serverTimeMs: number) => void;
    [ServerEvent.gameCountdown]: () => void;
}

export interface ClientEvents {
    [ClientEvent.register]: (data: {name: string}) => void;
    [ClientEvent.gameRequestSetup]: () => void;
    [ClientEvent.socketPong]?: (data: SendPong) => void;
}
