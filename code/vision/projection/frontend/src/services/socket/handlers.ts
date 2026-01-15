import type {StatusMsg } from './types';
import { setupGameState, updateGameState } from '../../core/gameStateStore';
import { Bus, Events } from '../eventbus/bus';
import { getSocket } from './socketIO';
import { ClientEvent, ServerEvent, ServerMessage } from './events';
import { GameSetup } from '../../models/game_updates/gameSetup';
import { GameUpdate } from '../../models/game_updates/gameUpdate';

export function onServerMessage(message: ServerMessage) {
  switch (message.event) {
    case ServerEvent.gameSetup: return onGameSetup(message.payload);
    case ServerEvent.gameUpdate: return onGameUpdate(message.payload);
    case ServerEvent.gameSetupComplete: return onSetupComplate();
    case ServerEvent.gameStart: return onGameStart();
    case ServerEvent.socketStatus: return onSocketStatus(message.payload);
    case ServerEvent.socketHeartbeat: return onSocketHeartbeat(message.payload);
    case ServerEvent.gameCountdown: return onGameCountdown();
    case ServerEvent.gamePlayerFinished: return onGamePlayerFinished(message.payload);
    case ServerEvent.gameAllPlayersFinished: return onGameAllPlayersFinished();
    case ServerEvent.gameResetUI: return onGameResetUI();
    default:
      console.warn('[onServerMessage] Unhandled event:', message.event, message.payload);
  }
}

export function onGameResetUI() {
    Bus.fire(Events.onResetUI);
}

export function onGameSetup(payload: GameSetup) {
    setupGameState(payload);
}

export function onSetupComplate() {
    Bus.fire(Events.onGameSetupComplete)
}

export function onGameStart() {
    Bus.fire(Events.onGameStart);
}

export function onGameCountdown() {
    Bus.fire(Events.onGameCountdown);
}

export function onGamePlayerFinished(payload: {playerId: number;}) {
    Bus.fire(Events.onPlayerFinished, payload.playerId);
}

export function onGameAllPlayersFinished() {
    Bus.fire(Events.onAllPlayersFinished);
}

export function onGameUpdate(payload: GameUpdate) {
    // console.log("Updating Data", payload);
    // const state = gameState.get();

    // Skip if the sequence is behind the last one we have
    // if (payload.sequence <= state.sequence) return;
    updateGameState(payload);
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