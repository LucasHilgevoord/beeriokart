import { GameState } from "../models/gameState";
import { GameUpdate } from "../models/game_updates/gameUpdate";

export const debugState: GameState = {
    countdownDuration: 3,
    projectorResolution: { width: 1920, height: 1080 },
    lapCount: 5,
    track: {
        id: 0,
        name: "Test",
        svg: "beeriokart-stadium.svg",
        playerStartPositions: [
            { x: 950, y: 840 },
            { x: 875, y: 960 },
            { x: 800, y: 840 },
            { x: 725, y: 960 },
            { x: 650, y: 840 },
            { x: 575, y: 960 }
        ],
        playerCardPositions: [
            { x: 650, y: 650 },
            { x: 1250, y: 650 },
            { x: 650, y: 450 },
            { x: 1250, y: 450 }
        ],
        checkpoints: [
            {
                id: 0,
                position: { x: 1125, y: 899 },
                width: 170,
                lineStart: { x: 1125, y: 1050 },
                lineEnd: { x: 1125, y: 770 }
            }
        ]
    },
    players: [
        {
            id: 0,
            kart: {
                id: 0,
                position: { x: 300, y: 200 },
                isOutOfBounds: false,
                currentCheckpointPos: { x: 400, y: 400 }
            },
            currentLap: 2,
            currentCheckpointIndex: 0,
            currentPlacement: 1,
            itemInventory: [1]
        },
        {
            id: 1,
            kart: {
                id: 1,
                position: { x: 200, y: 300 },
                isOutOfBounds: false,
                currentCheckpointPos: { x: 300, y: 300 }
            },
            currentLap: 1,
            currentCheckpointIndex: 0,
            currentPlacement: 2,
            itemInventory: [2]
        },
        {
            id: 2,
            kart: {
                id: 2,
                position: { x: 150, y: 400 },
                isOutOfBounds: false,
                currentCheckpointPos: { x: 200, y: 200 }
            },
            currentLap: 1,
            currentCheckpointIndex: 0,
            currentPlacement: 3,
            itemInventory: [1]
        },
        {
            id: 3,
            kart: {
                id: 3,
                position: { x: 200, y: 600 },
                isOutOfBounds: false,
                currentCheckpointPos: { x: 100, y: 100 }
            },
            currentLap: 1,
            currentCheckpointIndex: 0,
            currentPlacement: 4,
            itemInventory: [3]
        }
    ],
    itemboxes: {
        1: { id: 1, position: { x: 900, y: 100 }, isActive: true },
        2: { id: 2, position: { x: 900, y: 200 }, isActive: true },
        3: { id: 3, position: { x: 900, y: 850 }, isActive: true },
        4: { id: 4, position: { x: 900, y: 950 }, isActive: true }
    },
    maxCheckpointSkip: undefined,
    items: [],
    sequence: 0,
    timestamp: Date.now()
};

let updateSequence = 1;

export function generateRandomUpdate(state: GameState): GameUpdate {
    const players = Object.values(debugState.players).map((p) => ({
        ...p,
        kart: {
            ...p.kart,
            position: {
                x: Math.floor(Math.random() * state.projectorResolution.width),
                y: Math.floor(Math.random() * state.projectorResolution.height)
            },
            isOutOfBounds: Math.random() < 0.1
        },
        itemInventory: [Math.ceil(Math.random() * 3)]
    }));

    const items = [
        {
            id: 1,
            typeId: 0,
            position: {
                x: Math.random() * state.projectorResolution.width,
                y: Math.random() * state.projectorResolution.height
            },
            casterId: 1
        },
        {
            id: 2,
            typeId: 1,
            position: {
                x: Math.random() * state.projectorResolution.width,
                y: Math.random() * state.projectorResolution.height
            },
            casterId: 2
        },
        {
            id: 3,
            typeId: 2,
            position: {
                x: Math.random() * state.projectorResolution.width,
                y: Math.random() * state.projectorResolution.height
            },
            casterId: 2
        },
        {
            id: 4,
            typeId: 3,
            position: {
                x: Math.random() * state.projectorResolution.width,
                y: Math.random() * state.projectorResolution.height
            },
            casterId: 2
        }
    ];

    const itemboxes = Object.values(state.itemboxes).map((i) => ({
        ...i,
        isActive: Math.random() < 0.5
    }));

    return {
        updates: {
            players,
            items,
            itemboxes
        },
        sequence: updateSequence++,
        timestamp: Date.now()
    };
}