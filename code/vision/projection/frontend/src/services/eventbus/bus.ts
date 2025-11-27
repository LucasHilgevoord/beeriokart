import { EventBus } from "../../lib/event-bus";

export const Bus = new EventBus<GameEvents>();
export const Events = {
    onGameSetupDataFetched: 'onGameSetupDataFetched',
    onGameSetupComplete: 'onGameSetupComplete',
    onGameDataUpdated: 'onGameDataUpdated', // todo: prob a better name needed
    onGameTrigger: 'onGameTrigger',
    onGameStart: 'onGameStart',
    onGameCountdown: 'onGameCountdown'
} as const;

export type GameEvents = typeof Events[keyof typeof Events];