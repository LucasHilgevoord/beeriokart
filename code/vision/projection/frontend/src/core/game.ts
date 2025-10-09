import { Application, Assets } from 'pixi.js';
import { LayerManager } from '../layers/layoutManager';
import { CornerCalibration } from '../helpers/cornerCalibration';

import { config } from '../config';
import { CornerMarkers } from '../helpers/cornerMarkers';
import { Bus, Events } from '../services/eventbus/bus';
import { GameState } from './store';
import { ObjectService } from '../services/objects/objectService'
import { requestSetup } from '../services/socket/handlers';
import { GameTriggerDTO, GameUpdateDTO } from '../services/socket/dtos';
import { SplashScreen } from '../components/ui/splashscreen';

export class Game {
    public readonly app: Application;
    public readonly layers: LayerManager;
    public readonly objectService: ObjectService;

    private readonly enableDebug: boolean = true;
    private  markersVisible : boolean = true;

    private calibration: CornerCalibration | null = null;
    private cornerMarkers: CornerMarkers | null = null;

    private splashScreen?: SplashScreen;

    /// Listeners
    private onGameSetupFetched?: any;
    private onGameStart?: any;
    private onGameDataUpdated?: any;
    private onGameTrigger?: any;

    private debugStateSet: boolean = false;
    private debugState: GameState = {
        track: {
            id: 1,
            name:"Circuit 01",
            svgName:"circuit-01.svg",
            dimensions: { width: 1920, height: 1080, centerPos: { x:1920/2, y:1080/2} },
            lapCount: 3,
        },
        karts: {}, // no karts yet
        itemBoxes: {}, // no item boxes yet
        state: null,
        sequence: 0,
        timestamp: Date.now(),
    };

    constructor() {
        this.app = new Application();
        this.layers = new LayerManager();
        this.objectService = new  ObjectService();
    }

    async init() {
        await this.setupWindow();

        // Listen for keypress to toggle something
        if (this.enableDebug) {
            window.addEventListener('keydown', (e) => {
                if (e.key.toLowerCase() === config.controlsKeys.toggleCalibration) {
                    this.toggleCalibration();
                }
                if (e.key.toLowerCase() === config.controlsKeys.toggleCornerMarkers) {
                    this.markersVisible  = !this.markersVisible ;
                    this.showCornerMarkers(this.markersVisible );
                }
                if (e.key.toLowerCase() === config.controlsKeys.requestSetup) {
                    requestSetup();
                }
                if (e.key.toLowerCase() === config.controlsKeys.debugState) {
                    if (this.debugStateSet) {
                        console.log("Disabling debug state");
                        this.debugStateSet = false;
                        Bus.fire(Events.onGameSetupDataFetched, null);
                    } else {
                        console.log("Enabling debug state");
                        this.debugStateSet = true;
                        Bus.fire(Events.onGameSetupDataFetched, this.debugState);
                    }
                }
            });
        }

        // TODO: Show game placeholder
        this.onGameSetupFetched = Bus.addListener(Events.onGameSetupDataFetched, (state: GameState) => {
            this.removeSplashScreen();

            // this.onGameSetupFetched.unsubscribe();
            console.log("Game: onGameSetupFetched");
            this.setupGame(state)
        });
    }
    
    //#region Game States
    private async setupGame(state: GameState) {
        this.stopGame();

        console.log("Game: State - Setup", state);
        await this.loadAssets();
        await this.setupScene(state);

        this.showCornerMarkers(true);

        let onSetupComplete = Bus.addListener(Events.onGameSetupComplete, () => {
            onSetupComplete.unsubscribe();
            this.completeSetup()
        });
    }

    private completeSetup() {
        console.log("Game: State - Setup Completed");
        this.showCornerMarkers(false);

        this.onGameStart = Bus.addListener(Events.onGameStart, () => {
            this.onGameStart.unsubscribe();
            this.startGame();
        });
    }

    private async startGame() {
        console.log("Game: State - Start");
        this.onGameDataUpdated = Bus.addListener(Events.onGameDataUpdated, (update: GameUpdateDTO) => {
            this.objectService.updateObjects(update)
        });

        this.onGameTrigger = Bus.addListener(Events.onGameTrigger, (event: GameTriggerDTO) => {
            console.log("OnTrigger");
            this.onTrigger(event);
        });
    }

    public createSplashScreen() {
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

    public removeSplashScreen() {
        if (this.splashScreen) {
            this.splashScreen.view.destroy();
            this.splashScreen = undefined;
            console.log("Splash screen removed");
        }
    }


    private onTrigger(event: GameTriggerDTO) {
        // TODO: Should probably not be a string but fine for now.
        switch (event.name) {
            case 'itemBoxPicked':
                const itembox = this.objectService.itemBoxFactory.get(event.args.itemBoxId);
                if(itembox) {itembox.pickup();}
                break;
            case 'reviveItemBox':
                const reviveItemBox = this.objectService.itemBoxFactory.get(event.args.itemBoxId);
                if(reviveItemBox) {reviveItemBox.revive();}
            default:
                break;
        }
    }

    private stopGame() {
        this.onGameDataUpdated?.unsubscribe();
        this.onGameTrigger?.unsubscribe();
    }
    //#endregion

    private async setupWindow() {
        console.log("Game: Window setup");

        await this.app.init({
            background: 0x000000,
            resizeTo: window,
            // antialias: true,
        });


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
        ]);
    }
    
    private async setupScene(state: GameState) {
        const trackW = state.track.dimensions?.width ?? 1900;
        const trackH = state.track.dimensions?.height ?? 900;
        this.layers.circuit.setSize(trackW, trackH);

        // TODO: For testing we just center the track
        this.layers.circuit.setPosition(
            (this.app.renderer.width - trackW) / 2,
            (this.app.renderer.height - trackH) / 2,
        );
        // this.layers.circuit.setPosition(
        //     state.track.dimensions?.centerPos.x ?? (this.app.renderer.width - trackW) / 2,
        //     state.track.dimensions?.centerPos.y ?? (this.app.renderer.height - trackH) / 2,
        // );

        this.layers.circuit.Track?.setSize(trackW, trackH);
        await this.layers.circuit.Track?.setTrackSvg(config.trackPath + state.track.svgName);

        this.objectService.setupObjects(state);
    }

    private toggleCalibration() {
        if (this.calibration) {
            this.calibration.destroy();
            this.calibration = null;
            return;
        }
        this.calibration = new CornerCalibration(this.app, (rect) => {
            this.layers.circuit.setPosition(rect.x, rect.y);
            this.layers.circuit.setSize(rect.width, rect.height);
            
            if (this.layers.circuit.Track) 
                this.layers.circuit.Track.setSize(rect.width, rect.height);

            this.calibration?.destroy();
            this.calibration = null;
            if(this.cornerMarkers) 
                this.cornerMarkers.updateCorners(this.layers.circuit.getCorners());
        });
    }

    private showCornerMarkers(enabled: boolean)
    {
        if (!enabled) {
            if (this.cornerMarkers) {
                console.log("Hide corner markers");
                this.cornerMarkers.destroy?.();
                this.cornerMarkers = null;
            }
        } else {
            console.log("Show corner markers");
            this.cornerMarkers = new CornerMarkers(this.app, 100, this.layers.circuit.getCorners());
            this.cornerMarkers.create();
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