import type { GameTriggerDTO, GameSetupDTO, GameUpdateDTO, StatusMsg } from './dtos';
import {gameState, setupGameState, updateGameState } from '../../core/store';
import { Bus, Events } from '../eventbus/bus';
import { getSocket } from './socketIO';
import { ClientEvent, ServerEvent, ServerMessage } from './events';

export function onServerMessage(message: ServerMessage) {
  switch (message.event) {
    case ServerEvent.gameSetup: return onGameSetup(message.payload);
    case ServerEvent.gameUpdate: return onGameUpdate(message.payload);
    case ServerEvent.gameTrigger: return onGameTrigger(message.payload);
    case ServerEvent.gameSetupComplete: return onSetupComplate();
    case ServerEvent.gameStart: return onGameStart();
    case ServerEvent.socketStatus: return onSocketStatus(message.payload);
    case ServerEvent.socketHeartbeat: return onSocketHeartbeat(message.payload);
    default:
      console.warn('[onServerMessage] Unhandled event:', message.event, message.payload);
  }
}

export function onGameSetup(payload: GameSetupDTO) {
    setupGameState(payload);
}

export function onSetupComplate() {
    Bus.fire(Events.onGameSetupComplete)
}

export function onGameStart() {
    Bus.fire(Events.onGameStart);
}

export function onGameUpdate(payload: GameUpdateDTO) {
    console.log("Updating Data", payload);
    const state = gameState.get();

    // Skip if the sequence is behind the last one we have
    if (payload.sequence <= state.sequence) return;
    updateGameState(payload);
}

export function onGameTrigger(payload: GameTriggerDTO[]) {
    payload.forEach(event => {
        console.warn("Game Trigger", event);
        Bus.fire(Events.onGameTrigger, event);
    });
}

export function onSocketStatus(msg: StatusMsg) {
    console[msg.type === 'error' ? 'error' : msg.type === 'warn' ? 'warn' : 'info'](
        `[status] ${msg.message} - ${new Date(msg.timestamp).toISOString()}`
    );
}

export function onSocketHeartbeat(_serverTimeMs: number) {
    // console.log(`heartbeat - ${_serverTimeMs}`)
}

export function requestSetup() {
    getSocket().emit(ClientEvent.gameRequestSetup);
}