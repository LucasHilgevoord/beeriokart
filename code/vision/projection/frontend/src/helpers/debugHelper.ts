import { config } from "../config";
import { Bus, Events } from "../services/eventbus/bus";
import { requestSetup } from "../services/socket/handlers";
import { Game } from "../core/game";
import * as PIXI from "pixi.js";
import { GameState } from "../models/gameState";
import { debugState, generateRandomUpdate } from "./debugState";

export class DebugHelper {
    private debugState: GameState = debugState;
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
                    Bus.fire(Events.onGameDataUpdated, generateRandomUpdate(this.debugState));
                    break;

                case config.controlsKeys.toggleCheckpoints:
                    console.log("Toggling checkpoints")
                    this.game.layers.circuit.toggleCheckpoints();
                    break;
                case config.controlsKeys.finishPlayer:
                    if (this.finishedPlayers) {
                        for (const player of Object.values(this.debugState.players)) {
                            player.currentLap = 0;
                            this.game.objectService.playerCardFactory.get(player.id)?.resetCard();
                        }
                    } else {
                        for (const player of Object.values(this.debugState.players)) {
                            player.currentLap = this.debugState.lapCount;
                            this.game.SetPlayerFinished(player.id);
                        }
                        
                        console.log("sending all players finished");
                        this.game.ShowFinishUI();
                    }
                    this.finishedPlayers = !this.finishedPlayers;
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
