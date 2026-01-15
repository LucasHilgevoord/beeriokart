import { ProjectorResolution } from '../models/game_objects/projector';
import { Track } from '../models/game_objects/track';
import { GameSetup } from '../models/game_updates/gameSetup';
import { GameUpdate } from '../models/game_updates/gameUpdate';
import { GameState } from '../models/gameState';
import { Bus, Events } from '../services/eventbus/bus';

/** Create an initial empty game state */
function createGameState(): GameState {
    return {
        countdownDuration: 0,
        projectorResolution: {} as ProjectorResolution,
        lapCount: 0,
        track: {} as Track,
        players: {},
        itemboxes: {},
        items: {},
        sequence: 0,
        timestamp: 0,
        maxCheckpointSkip: undefined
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

export function setupGameState(setupData: GameSetup) {
    console.log("Setting up game state...", setupData);
    let newState = gameState.set(state => {
        state.projectorResolution = setupData.projectorResolution;
        state.track = setupData.track;
        state.lapCount = setupData.lapCount;
        state.countdownDuration = setupData.countdownDuration;

        // Put the kart data into the records
        state.players = Object.fromEntries(
            (setupData.objects.players ?? []).map(player => [player.id, player])
        );

        // Put the itemboxes into the records
        state.itemboxes = Object.fromEntries(
            (setupData.objects.itemboxes ?? []).map(b => [b.id, b])
        );

        state.sequence = 0;
        state.timestamp = setupData.timestamp;
        return state;
    });

    Bus.fire(Events.onGameSetupDataFetched, newState);
}

export function updateGameState(data: GameUpdate) {
    gameState.set(state => {
        data.updates?.players?.forEach(player => { state.players[player.id] = player; });
        data.updates?.itemboxes?.forEach(itembox => { state.itemboxes[itembox.id] = itembox; });
        data.updates?.items?.forEach(item => { state.items[item.id] = item; });

        state.sequence = data.sequence;
        state.timestamp = data.timestamp;
        return state;
    });
    Bus.fire(Events.onGameDataUpdated, data);
}