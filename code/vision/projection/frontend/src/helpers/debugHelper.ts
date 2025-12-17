import { config } from "../config";
import { Bus, Events } from "../services/eventbus/bus";
import { requestSetup } from "../services/socket/handlers";
import { Game } from "../core/game";
import * as PIXI from "pixi.js";
import { GameState } from "../models/gameState";
import { GameUpdate } from "../models/game_updates/gameUpdate";

export class DebugHelper {
    private debugState: GameState = {
        countdownDuration: 3,
        projectorResolution: { width: 1920, height: 1080 },
        lapCount: 5,
        track: {
            id: 0,
            name: "Test",
            svg: "beeriokart-stadium.svg",
            playerStartPositions: [
                {x: 100, y: 100},
                {x: 200, y: 200}
            ],
            playerCardPositions: [ 
                { x: 650, y: 650 }, 
                { x: 1250, y: 650 },
                { x: 650, y: 450 }, 
                { x: 1250, y: 450 }
            ],
            checkpoints: [
                {id: 0, position: { x: 1125, y: 899 }, width: 170, lineStart: {x: 1125, y: 1050.0}, lineEnd: {x: 1125.0, y: 770.0}},
            ],
        },
        players: [
            {
                id: 1,
                kart: { id: 0, position: { x: 300, y: 200 }, isOutOfBounds: false, currentCheckpointPos: {x: 400, y: 400}},
                currentLap: 2,
                currentCheckpointIndex: 0,
                currentPlacement: 1,
                itemInventory: [1]
            },
            {
                id: 2,
                kart: { id: 1, position: { x: 200, y: 300 }, isOutOfBounds: false, currentCheckpointPos: {x: 300, y: 300}},
                currentLap: 1,
                currentCheckpointIndex: 0,
                currentPlacement: 2,
                itemInventory: [2]
            },
            {
                id: 3,
                kart: { id: 2, position: { x: 150, y: 400 }, isOutOfBounds: false, currentCheckpointPos: {x: 200, y: 200}},
                currentLap: 1,
                currentCheckpointIndex: 0,
                currentPlacement: 3,
                itemInventory: [1]
            },
            {
                id: 4,
                kart: { id: 3, position: { x: 200, y: 600 }, isOutOfBounds: false, currentCheckpointPos: {x: 100, y: 100}},
                currentLap: 1,
                currentCheckpointIndex: 0,
                currentPlacement: 4,
                itemInventory: [3]
            }
        ],
        itemboxes: {
            1: { id: 1, position: { x: 900, y: 100 }, isActive: true},
            2: { id: 2, position: { x: 900, y: 200 }, isActive: true},
            3: { id: 3, position: { x: 900, y: 850 }, isActive: true},
            4: { id: 4, position: { x: 900, y: 950 }, isActive: true},
        },
        items: [],
        sequence: 0,
        timestamp: Date.now(),
    };

    private updateSequence = 1;
    private generateRandomUpdate(): GameUpdate {
        const players = Object.values(this.debugState.players).map((p) => ({
            ...p,
            kart: {
                ...p.kart,
                position: {
                    x: Math.floor(Math.random() * this.debugState.projectorResolution.width),
                    y: Math.floor(Math.random() * this.debugState.projectorResolution.height)
                },
                isOutOfBounds: Math.random() < 0.1
            },
            itemInventory: [
                Math.ceil(Math.random() * 3)
            ],
        }));

        const items = [
            {
                id: 1,
                typeId: 0,
                position: {
                    x: Math.random() * this.debugState.projectorResolution.width,
                    y: Math.random() * this.debugState.projectorResolution.height
                },
                casterId: 1
            },
            {
                id: 2,
                typeId: 1,
                position: {
                    x: Math.random() * this.debugState.projectorResolution.width,
                    y: Math.random() * this.debugState.projectorResolution.height
                },
                casterId: 2
            },
            {
                id: 3,
                typeId: 2,
                position: {
                    x: Math.random() * this.debugState.projectorResolution.width,
                    y: Math.random() * this.debugState.projectorResolution.height
                },
                casterId: 2
            },
            {
                id: 4,
                typeId: 3,
                position: {
                    x: Math.random() * this.debugState.projectorResolution.width,
                    y: Math.random() * this.debugState.projectorResolution.height
                },
                casterId: 2
            }
        ];

        const itemBoxes = Object.values(this.debugState.itemboxes).map((i) => ({
            ...i,
            isActive: Math.random() < 0.5
        }))
        return {
            updates: {
                players: players,
                items: items,
                itemboxes: itemBoxes
            },
            sequence: this.updateSequence++,
            timestamp: Date.now()
        };
    }

    private game: Game;
    private fpsText?: PIXI.Text;
    private fpsBg?: PIXI.Graphics;
    private fpsVisible = false;
    private finishedPlayers: boolean = false;

    private currentTrackId = this.debugState.track.id;
    private tracks = ["beeriokart-stadium.svg", "circuit-0.svg"]

    constructor(game: Game) {
        this.game = game;
    }

    public createInputHandlers() {
        window.addEventListener("keydown", (e) => {
            const key = e.key.toLowerCase();

            switch (key) {
                case config.controlsKeys.toggleCornerMarkers: {
                    const isVisible = this.game.getCornerMarkersVisibility();
                    this.game.setCornerMarkersVisibility(!isVisible);
                    break;
                }

                case config.controlsKeys.requestSetup:
                    // TODO: This crashes when you send it twice
                    requestSetup();
                    break;

                case config.controlsKeys.debugState:
                    console.log("Sending debug game state");
                    Bus.fire(Events.onGameSetupDataFetched, this.debugState);
                    break;
                
                case config.controlsKeys.startGame:
                    // Press twice to trigger both setupComplete and startgame
                    this.forceStartGame();
                    break;

                case config.controlsKeys.toggleSplashScreen:
                    this.game.toggleSplashScreen();
                    break;

                case config.controlsKeys.nextTrack:
                    this.nextTrack();
                    break;
                case config.controlsKeys.toggleFPS:
                    this.toggleFPSCounter();
                    break;

                case config.controlsKeys.toggleCountdown:
                    this.game.startCountdown(3);
                    break;

                case config.controlsKeys.debugUpdateGameState:
                    Bus.fire(Events.onGameDataUpdated, this.generateRandomUpdate());
                    break;
                case config.controlsKeys.finishPlayer:
                    this.finishedPlayers = !this.finishedPlayers;

                    if (this.finishedPlayers) {
                        for (const player of Object.values(this.debugState.players)) {
                            // Reset card
                            player.currentLap = 0;
                            this.game.objectService.playerCardFactory.get(player.id)?.resetCard();
                        }
                    } else {
                        for (const player of Object.values(this.debugState.players)) {
                            player.currentLap = this.debugState.lapCount;
                            this.game.SetPlayerFinished(player.id);
                            Bus.fire(Events.onPlayerFinished, player.id);
                        }

                        Bus.fire(Events.onAllPlayersFinished);
                    }
                    break;
            }
        });
    }

    public nextTrack() {
        if (this.currentTrackId === undefined) return;
        const nextId = (this.currentTrackId + 1) % this.tracks.length;
        this.game.layers.circuit.changeTrack(nextId, this.tracks[nextId]);
        this.currentTrackId = nextId;
    }

    private async forceStartGame() {
        Bus.fire(Events.onGameSetupComplete);
        Bus.fire(Events.onGameStart);
    }

    private toggleFPSCounter() {
        if (this.fpsVisible) {
            if (this.fpsText) {
                this.game.app.stage.removeChild(this.fpsText);
                this.fpsText.destroy();
                this.fpsText = undefined;
            }
            if (this.fpsBg) {
                this.game.app.stage.removeChild(this.fpsBg);
                this.fpsBg.destroy();
                this.fpsBg = undefined;
            }
            this.fpsVisible = false;
            return;
        }

        this.fpsVisible = true;

        // Background box
        this.fpsBg = new PIXI.Graphics().rect(0, 0, 120, 30);
        this.fpsBg.fill(0xff0000);
        this.fpsBg.zIndex = 998;

        // FPS text
        this.fpsText = new PIXI.Text("FPS: 0", {
            fill: "#000000",
            fontFamily: "monospace",
            fontSize: 18,
        });
        this.fpsText.position.set(10, 6);
        this.fpsText.zIndex = 999;

        // Add background first, then text
        this.fpsBg.position.set(5, 5);
        this.game.app.stage.addChild(this.fpsBg);
        this.game.app.stage.addChild(this.fpsText);

        this.game.app.ticker.add(this.updateFPS, this);
    }

    private updateFPS() {
        if (!this.fpsVisible || !this.fpsText) return;
        this.fpsText.text = `FPS: ${this.game.app.ticker.FPS.toFixed(1)}`;
    }
}
