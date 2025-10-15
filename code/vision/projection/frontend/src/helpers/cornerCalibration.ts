// Unused class for now, might be useful later
import { Application, Graphics, Rectangle, FederatedPointerEvent } from 'pixi.js';
import { config } from '../config';

type Rect = { x: number; y: number; width: number; height: number };

export class CornerCalibration {
    private app: Application;
    private overlay: Graphics;
    private firstPt: { x: number; y: number } | null = null;
    private onDone: (rect: Rect) => void;
    private borderColor = 0x00ff88;

    constructor(app: Application, onComplete: (rect: Rect) => void) {
        this.app = app;
        this.onDone = onComplete;

        this.overlay = new Graphics();
        this.overlay.eventMode = 'static';
        this.overlay.cursor = 'crosshair';
        this.resizeHitArea();
        this.app.stage.addChild(this.overlay);

        window.addEventListener('resize', this.resizeHitArea);
        window.addEventListener('keydown', this.handleKeyDown);
        this.overlay.on('pointerdown', this.handleDown);
        this.overlay.on('pointermove', this.handleMove);
    }

    public destroy() {
        window.removeEventListener('resize', this.resizeHitArea);
        window.removeEventListener('keydown', this.handleKeyDown);
        this.overlay.removeAllListeners();
        this.overlay.destroy();
    }

    private resizeHitArea = () => {
        this.overlay.hitArea = new Rectangle(0, 0, this.app.renderer.width, this.app.renderer.height);
    };

    private getLocal(e: FederatedPointerEvent) { return { x: e.globalX, y: e.globalY }; }

    private handleDown = (ev: FederatedPointerEvent) => {
        const point = this.getLocal(ev);
        if (!this.firstPt) {
            this.firstPt = point;
            this.drawFirst(point);
            return;
        }
        const first = this.firstPt; this.firstPt = null;
        const left = Math.min(first.x, point.x);
        const right = Math.max(first.x, point.x);
        const top = Math.min(first.y, point.y);
        const bottom = Math.max(first.y, point.y);
        const rect: Rect = { x: left, y: top, width: right - left, height: bottom - top };
        this.onDone(rect);
    };

    private handleMove = (ev: FederatedPointerEvent) => {
        if (!this.firstPt) return;
        const p = this.getLocal(ev);
        this.overlay.clear();
        const x = Math.min(this.firstPt.x, p.x);
        const y = Math.min(this.firstPt.y, p.y);
        const w = Math.abs(p.x - this.firstPt.x);
        const h = Math.abs(p.y - this.firstPt.y);
        this.overlay.rect(x, y, w, h).stroke({ width: 2, color: this.borderColor, alpha: 0.9 });
        this.overlay.circle(this.firstPt.x, this.firstPt.y, 4).fill({ color: this.borderColor, alpha: 0.9 });
    };

    private handleKeyDown = (e: KeyboardEvent) => {
        if (e.key === config.controlsKeys.cancelCalibration || e.code === config.controlsKeys.cancelCalibration) {
            this.firstPt = null;
            this.overlay.clear();
        }
    };

    private drawFirst(point: { x: number; y: number }) {
        this.overlay.clear();
        this.overlay.circle(point.x, point.y, 4).fill({ color: this.borderColor, alpha: 0.9 });
    }
}