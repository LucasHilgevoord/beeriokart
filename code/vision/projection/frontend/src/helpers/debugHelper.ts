import { config } from "../config";
import { Bus, Events } from "../services/eventbus/bus";
import { requestSetup } from "../services/socket/handlers";
import { Game } from "../core/game";
import * as PIXI from "pixi.js";
import { GameState } from "../models/gameState";

export class DebugHelper {
    private debugState: GameState = {
        projectorResolution: { width: 1920, height: 1080, centerPos: { x: 1920 / 2, y: 1080 / 2 } },
        track: {
            id: 0,
            name: "Test",
            svg: "beeriokart-stadium.svg",
            playerStartPositions: [
                {x: 100, y: 100},
                {x: 200, y: 200}
            ]
        },
        karts: {
            1: { id: 1, position: { x: 100, y: 100 }, isOutOfBounds: false},
            2: { id: 2, position: { x: 200, y: 200 }, isOutOfBounds: false},
        },
        itemboxes: {
            1: { id: 1, position: { x: 400, y: 400 }, isActive: true},
            2: { id: 2, position: { x: 500, y: 500 }, isActive: true},
        },
        sequence: 0,
        timestamp: Date.now(),
    };

    private game: Game;
    private fpsText?: PIXI.Text;
    private fpsBg?: PIXI.Graphics;
    private fpsVisible = false;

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

                case config.controlsKeys.toggleSplashScreen:
                    this.game.toggleSplashScreen();
                    break;

                case config.controlsKeys.nextTrack:
                    this.nextTrack();
                    break;
                case config.controlsKeys.toggleFPS:
                    this.toggleFPSCounter();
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
