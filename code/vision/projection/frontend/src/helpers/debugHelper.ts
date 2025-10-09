import { config } from "../config";
import { GameState } from "../core/store";
import { Bus, Events } from "../services/eventbus/bus";
import { requestSetup } from '../services/socket/handlers';
import { Game } from "../core/game";

export class DebugHelper {
    private debugState: GameState = {
        track: {
            id: 0,
            dimensions: { width: 1920, height: 1080, centerPos: { x:1920/2, y:1080/2} },
            lapCount: 3,
        },
        karts: {},
        itemBoxes: {},
        state: null,
        sequence: 0,
        timestamp: Date.now(),
    };
    private game: Game;

    constructor(game: Game) {
        this.game = game;
    }

    public createInputHandlers()
    {
        window.addEventListener('keydown', (e) => {
            const key = e.key.toLowerCase();

            switch (key) {
                case config.controlsKeys.toggleCornerMarkers: {
                    const isVisible = this.game.getCornerMarkersVisibility();
                    this.game.setCornerMarkersVisibility(!isVisible);
                    break;
                }

                case config.controlsKeys.requestSetup:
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
                    this.game.layers.circuit.nextTrack();
                    break;
            }
        });
    }
}