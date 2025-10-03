import { Bus, Events } from '../services/eventbus/bus';
import type { KartDTO, ItemBoxDTO, GameUpdateDTO, GameSetupDTO, TrackDTO } from '../services/socket/dtos';

export type GameState = {
    track: TrackDTO;
    karts: Record<number, KartDTO>;
    itemBoxes: Record<number, ItemBoxDTO>;
    state: null; // TODO (Setup, Ingame, Paused, etc.)
    sequence: number;
    timestamp: number;
};

/** Create an initial empty game state */
function createGameState(): GameState {
    return {
        track: {} as TrackDTO,
        karts: {},
        itemBoxes: {},
        state: null, // TODO
        sequence: 0,
        timestamp: 0,
    };
}

// Define the game state
let state: GameState = createGameState();
export const gameState = {
    get: ()=> state,
    set: (mutate: (newState: GameState) => GameState) => {
        // Note: Why mutate? Because we don't want to replace, we want to update the existing object
        mutate(state);
        return state;
    }
}

export function setupGameState(setupData: GameSetupDTO) {
    console.log("Setting up game state...");
    let newState = gameState.set(state => {
        state.track = setupData.track;

        state.karts = Object.fromEntries(
            setupData.objects.karts.map(kart => [kart.id, kart])
        );

        state.itemBoxes = Object.fromEntries(
            setupData.objects.itemBoxes.map(itembox => [itembox.id, itembox])
        );

        state.sequence = 0;
        state.timestamp = setupData.timestamp;
        return state;
    });

    Bus.fire(Events.onGameSetupDataFetched, newState);
}

export function updateGameState(data: GameUpdateDTO) {
    gameState.set(state => {
        data.updates?.karts?.forEach(kart => { state.karts[kart.id] = kart; });
        data.updates?.itemBoxes?.forEach(itembox => { state.itemBoxes[itembox.id] = itembox; });

        state.sequence = data.sequence;
        state.timestamp = data.timestamp;
        return state;
    });

    Bus.fire(Events.onGameDataUpdated, data);
}