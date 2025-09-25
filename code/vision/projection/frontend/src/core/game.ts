import { Application, Assets } from 'pixi.js';
import { LayerManager } from '../layers/layoutManager';
import { CornerCalibration } from '../helpers/cornerCalibration';

import gameData from '../data/gameData.json';
import { config } from '../config';
import { CornerMarkers } from '../helpers/cornerMarkers';

export type GameInitOptions = {
    background?: number | string;
    resizeTo?: Window | HTMLElement;
};

export class Game {
    public readonly app: Application;
    public readonly layers: LayerManager;
    private calibration: CornerCalibration | null = null;
    private cornerMarkers: CornerMarkers | null = null;

    constructor() {
        this.app = new Application();
        this.layers = new LayerManager();
    }

    async init(opts: GameInitOptions = {}) {
        await this.app.init({
            background: opts.background ?? 0x000000,
            resizeTo: opts.resizeTo ?? window,
            // antialias: true,
        });

        // Setup layers and handle resizing
        this.layers.mount(this.app.stage, this.app.renderer.width, this.app.renderer.height);
        const handleResize = () => {
            this.layers.resize(this.app.renderer.width, this.app.renderer.height);
        };
        window.addEventListener('resize', handleResize);
        handleResize();

        await this.loadAssets();
        await this.setupGame();
        
        // Listen for keypress to toggle calibration mode
        window.addEventListener('keydown', (e) => {
            if (e.key.toLowerCase() === config.controlsKeys.toggleCalibration) {
                this.toggleCalibration();
            }
            if (e.key.toLowerCase() === config.controlsKeys.toggleCornerMarkers) {
                this.toggleCornerMarkers();
            }
        });
    }

    private async loadAssets() {
        // TODO: this should probably be converted to a AssetManager?
        await Assets.load([
            "/assets/objects/itembox/itembox-spritesheet.json",
        ]);
    }
    
    private async setupGame() {
        // Load default track (temp)
        const trackW = 1900;
        const trackH = 900;
        this.layers.circuit.setSize(trackW, trackH);
        this.layers.circuit.setPosition(
            (this.app.renderer.width - trackW) / 2,
            (this.app.renderer.height - trackH) / 2,
        );
        this.layers.circuit.Track?.setSize(trackW, trackH);
        await this.layers.circuit.Track?.setTrackSvg(config.tracks[1].filePath);
        
        // Load some test objects
        this.layers.circuit.objects.loadFromData(gameData.objects);

        // Start the game loop
        this.app.ticker.add((ticker) => {
            const deltaTime = ticker.deltaMS / 1000;
            this.layers.circuit.objects.update(deltaTime);
        });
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

    private toggleCornerMarkers()
    {
        if (this.cornerMarkers) {
                this.cornerMarkers.destroy?.();
                this.cornerMarkers = null;
        } else {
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