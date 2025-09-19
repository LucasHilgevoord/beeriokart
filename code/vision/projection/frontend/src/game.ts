import { Application } from 'pixi.js';
import { Track } from './components/track';
import { CornerCalibration } from './helpers/corner-calibration';
import { config } from './config';

export class Game {
    public readonly app: Application;

    constructor() {
        this.app = new Application();
    }

    async init(opts: { background?: number | string; resizeTo?: Window | HTMLElement } = {}) {
        // Initialize the PIXI application
        await this.app.init({
            background: opts.background ?? 0x000000,
            resizeTo: opts.resizeTo ?? window,
        });

        // Create a track and center it in the window
        const trackW = 1280;
        const trackH = 900;
        const track = new Track({
            width: trackW,
            height: trackH,
            x: window.innerWidth / 2 - trackW / 2,
            y: window.innerHeight / 2 - trackH / 2,
            strokeWidth: 2,
            strokeColor: 0xffcc00,
            padding: 0,
        }).attachTo(this.app.stage);

        // Load a track SVG
        await track.setTrackSvg('/assets/track/circuit-00.svg');

        // Calibration handling
        let calibration: CornerCalibration | null = null;
        const toggleCalibration = () => {
            if (calibration) {
                calibration.destroy?.();
                calibration = null;
            } else {
                calibration = new CornerCalibration(this.app, ({ x, y, width, height }) => {
                    track.setPosition(x, y).setSize(width, height);
                });
            }
        };

        // Listen for the calibration toggle key
        window.addEventListener('keydown', (e) => {
            if (e.key.toLowerCase() === config.controlsKeys.toggleCalibration) {
                toggleCalibration();
            }
        });
    }

    // Mount the PIXI canvas to a DOM element
    public mount(element: HTMLElement): void {
        element.appendChild(this.app.canvas);
        this.app.canvas.style.position = 'absolute';
        this.app.canvas.style.top = '0';
        this.app.canvas.style.left = '0';
    }
}
