import { Application, Assets } from 'pixi.js';
import { LayerManager } from '../layers/layoutManager';
import { CornerMarkers } from '../helpers/cornerMarkers';
import { Bus, Events } from '../services/eventbus/bus';
import { ObjectService } from '../services/objects/objectService'
import { SplashScreen } from '../components/ui/splashscreen';
import { DebugHelper } from '../helpers/debugHelper';
import { GameUpdate } from '../models/game_updates/gameUpdate';
import { GameState } from '../models/gameState';
import { Countdown } from '../components/ui/countdown';
import { Finish } from '../components/ui/finish';

export class Game {
    public readonly app: Application;
    public readonly layers: LayerManager;
    public readonly objectService: ObjectService;

    private readonly enableDebug: boolean = true;

    private splashScreen?: SplashScreen;
    private countdown?: Countdown;
    private cornerMarkers: CornerMarkers | null = null;
    private debugHelper?: DebugHelper;
    private finishUI?: Finish;

    /// Listeners
    private onGameSetupFetched?: any;
    private onGameStart?: any;
    private onGameDataUpdated?: any;
    private onGameCountdown?: any;
    private onPlayerFinished?: any;
    private onAllPlayersFinished?: any;
    private onResetUI?: any;

    constructor() {
        this.app = new Application();
        this.layers = new LayerManager();
        this.objectService = new ObjectService();
    }

    async init() {
        await this.setupWindow();

        // Listen for keypress to toggle something
        if (this.enableDebug) {
            this.debugHelper = new DebugHelper(this);
            this.debugHelper.createInputHandlers();
        }
        
        this.onGameSetupFetched = Bus.addListener(Events.onGameSetupDataFetched, (state: GameState) => {
            this.removeSplashScreen();

            // If we were already in a game, stop it first and reset listeners
            // this.onGameSetupFetched.unsubscribe();
            if (this.onGameSetupFetched) {
                this.stopGame();
            }

            console.log("Game: onGameSetupFetched");
            this.setupGame(state)
        });
    }
    
    //#region Game States
    private async setupGame(state: GameState) {
        this.stopGame();
        console.log("Game: State - Setup", state);
        await this.setupScene(state);

        this.setCornerMarkersVisibility(true);

        let onSetupComplete = Bus.addListener(Events.onGameSetupComplete, () => {
            onSetupComplete.unsubscribe();
            this.completeSetup(state)
            this.layers.circuit.drawFinish(state.track)
            this.layers.circuit.drawCheckpoints(state.track.checkpoints)
        });
    }

    private completeSetup(state: GameState) {
        console.log("Game: State - Setup Completed");
        this.setCornerMarkersVisibility(false);

        this.onGameCountdown = Bus.addListener(Events.onGameCountdown, () => {
            this.startCountdown(state.countdownDuration);
        });

        this.onResetUI = Bus.addListener(Events.onResetUI, () => {
            this.resetUI();
        })

        this.onGameStart = Bus.addListener(Events.onGameStart, () => {
            this.onGameStart.unsubscribe();
            this.startGame();
        });
    }

    private async startGame() {
        console.log("Game: State - Start");
        this.onGameDataUpdated = Bus.addListener(Events.onGameDataUpdated, (update: GameUpdate) => {
            this.objectService.updateObjects(update)
        });

        this.onPlayerFinished = Bus.addListener(Events.onPlayerFinished, (playerId: number) => {
            this.setPlayerFinished(playerId);
        });

        this.onAllPlayersFinished = Bus.addListener(Events.onAllPlayersFinished, () => {
            console.log("All players finished the race!");
            // this.onPlayerFinished?.unsubscribe();
            // this.onAllPlayersFinished?.unsubscribe();
            this.showFinishUI();
        });
    }

    private async createCountdown(countdownDuration: number) {
        const centerX = this.app.renderer.width / 2;
        const centerY = this.app.renderer.height / 2;
        this.countdown = new Countdown({
            x: centerX,
            y: centerY,
            size: 150,
            timerDuration: countdownDuration,
        });
        this.app.stage.addChild(this.countdown.gfx);
        await this.countdown.startCountdown();
    }

    private createSplashScreen() {
        const centerX = this.app.renderer.width / 2;
        const centerY = this.app.renderer.height / 2;

        this.splashScreen = new SplashScreen({
            width: 200,
            height: 200,
            x: centerX,
            y: centerY,
            padding: 0,
            imageSrc: "/assets/logo/beeriokart-logo.png"
        });

        this.app.stage.addChild(this.splashScreen.view);
        console.log("Splash screen created and centered");
    }

    private removeSplashScreen() {
        if (this.splashScreen) {
            this.splashScreen.view.destroy();
            this.splashScreen = undefined;
            console.log("Splash screen removed");
        }
    }

    public async startCountdown(countdownDuration: number) {
        if(this.countdown) {
            await this.countdown.startCountdown();
        } else {
            await this.createCountdown(countdownDuration);
        }
    }

    public toggleSplashScreen() {
        if (this.splashScreen) {
            this.removeSplashScreen();
        } else {
            this.createSplashScreen();
        }
    }

    private stopGame() {
        this.resetGameListeners();
    }

    private resetGameListeners() {
        this.onGameCountdown?.unsubscribe();
        this.onGameStart?.unsubscribe();
        this.onGameDataUpdated?.unsubscribe();
        this.onPlayerFinished?.unsubscribe();
        this.onAllPlayersFinished?.unsubscribe();
        this.onResetUI?.unsubscribe();

        this.onGameCountdown = undefined;
        this.onGameStart = undefined;
        this.onGameDataUpdated = undefined;
        this.onPlayerFinished = undefined;
        this.onAllPlayersFinished = undefined;
        this.onResetUI = undefined;
    }
    //#endregion

    private async setupWindow() {
        console.log("Game: Window setup");

        await this.app.init({
            background: 0x000000,
            powerPreference: 'high-performance',
            preserveDrawingBuffer: false,
            resizeTo: window,
            antialias: false,
        });
        
        await this.loadAssets();
        this.createSplashScreen();
        
        // Setup layers and handle resizing
        this.layers.mount(this.app.stage, this.app.renderer.width, this.app.renderer.height);
        this.layers.circuit.container.addChild(this.objectService.container);
        this.objectService.container.zIndex = 100;

        const handleResize = () => { this.layers.resize(this.app.renderer.width, this.app.renderer.height);};
        window.addEventListener('resize', handleResize);
        handleResize();
    }

    private async loadAssets() {
        // TODO: this should probably be converted to a AssetManager?
        await Assets.load([
            "/assets/objects/itembox/itembox-spritesheet.json",
            "/assets/logo/beeriokart-logo.png",
            "/assets/objects/items/0.png",
            "/assets/objects/items/1.png",
            "/assets/objects/items/2.png",
            "/assets/objects/items/3.png",
            "/assets/objects/items/4.png",
            "/assets/objects/items/5.png",
            "/assets/objects/placements/1.png",
            "/assets/objects/placements/2.png",
            "/assets/objects/placements/3.png",
            "/assets/objects/placements/4.png",
            "/assets/objects/placements/finish-small.png",
            "/assets/objects/placements/finish.png",
        ]);
    }
    
    private async setupScene(state: GameState) {
        const trackW = state.projectorResolution.width ?? 800;
        const trackH = state.projectorResolution.height ?? 500;
        this.layers.circuit.setSize(trackW, trackH);

        this.layers.circuit.setPosition(
            (this.app.renderer.width - trackW) / 2,
            (this.app.renderer.height - trackH) / 2,
        );

        this.layers.circuit.Track?.setSize(trackW, trackH);
        await this.layers.circuit.Track?.setTrack(state.track.id, state.track.svg);
        await this.layers.circuit.Track?.drawStartGrid(state.track.playerStartPositions ?? []);

        this.objectService.setupObjects(state);
    }

    public setCornerMarkersVisibility(enabled: boolean) {
        if (!this.cornerMarkers) {
            // Initialize once
            this.cornerMarkers = new CornerMarkers(this.app, 100, this.layers.circuit.getCorners());
            this.cornerMarkers.create();
        }
        
        if (enabled) {
            console.log("Show corner markers");
            this.cornerMarkers.show(this.layers.circuit.getCorners());
        } else {
            console.log("Hide corner markers");
            this.cornerMarkers.hide();
        }
    }

    public getCornerMarkersVisibility(): boolean {
        if (!this.cornerMarkers) return false;
        return this.cornerMarkers.getVisibility();
    }
    
    public setPlayerFinished(playerId: number) {
        console.log(`Player ${playerId} has finished the race!`);

        // Update the player card to show finished status
        const playerCard = this.objectService.playerCardFactory.get(playerId);
        if (playerCard) {
            playerCard.resetCard();
            playerCard.isFinished = true;
            playerCard.drawFinishedIcon();
        }
    }

    public showFinishUI() {
        console.log("Showing finish UI...");
        if (!this.finishUI) {
            const centerX = this.app.renderer.width / 2;
            const centerY = this.app.renderer.height / 2;
            this.finishUI = new Finish({ x: centerX, y: centerY });
            this.app.stage.addChild(this.finishUI.gfx);
        }
        this.finishUI.showFinish();
    }

    public resetUI() {
        for (let playerId = 0; playerId < 3; playerId++) {
            const playerCard = this.objectService.playerCardFactory.get(playerId);
            if(playerCard) {
                playerCard.isFinished = false;
                playerCard.resetCard();
            }
            console.log(`Resetting playercard: ${playerCard}`)
        }
    }

    mount(element: HTMLElement) {
        element.appendChild(this.app.canvas);
        Object.assign(this.app.canvas.style, {
            position: 'fixed',
            inset: '0',
            width: '100vw',
            height: '100vh',
            display: 'block',
        });
    }
}