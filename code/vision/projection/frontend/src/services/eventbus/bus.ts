import { EventBus } from "../../lib/event-bus";

export const Bus = new EventBus<GameEvents>();
export const Events = {
    onGameSetupDataFetched: 'onGameSetupDataFetched',
    onGameSetupComplete: 'onGameSetupComplete',
    onGameDataUpdated: 'onGameDataUpdated',
    onGameStart: 'onGameStart',
    onGameCountdown: 'onGameCountdown',
    onPlayerFinished: 'onPlayerFinished',
    onAllPlayersFinished: 'onAllPlayersFinished',
} as const;

export type GameEvents = typeof Events[keyof typeof Events];