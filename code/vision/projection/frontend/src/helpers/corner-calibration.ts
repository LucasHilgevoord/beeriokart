import { Application, Graphics, Rectangle, FederatedPointerEvent } from 'pixi.js';
type Rect = { x: number; y: number; width: number; height: number };

export class CornerCalibration {
    private app: Application;
    private overlay: Graphics;

    private firstPt: { x: number; y: number } | null = null;
    private onDone: (rect: Rect) => void;
    private color = 0x00ff88;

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

    private getLocal(e: FederatedPointerEvent) {
        return { x: e.globalX, y: e.globalY };
    }

    private handleDown = (ev: FederatedPointerEvent) => {
        const point = this.getLocal(ev);

        if (!this.firstPt) {
            this.firstPt = point;
            this.drawFirstPoint(point);
            return;
        }

        const first = this.firstPt;
        this.firstPt = null;
        this.overlay.clear();

        const left = Math.min(first.x, point.x);
        const right = Math.max(first.x, point.x);
        const top = Math.min(first.y, point.y);
        const bottom = Math.max(first.y, point.y);

        const rect: Rect = { x: left, y: top, width: right - left, height: bottom - top };
        this.onDone(rect);
    };

    private handleKeyDown = (e: KeyboardEvent) => {
        if (e.key === 'Escape' || e.code === 'Escape') {
            if (this.firstPt) {
                this.firstPt = null;
                this.overlay.clear();
            }
        }
    };

    private drawFirstPoint(point: { x: number; y: number }) {
        this.overlay.clear();
        this.overlay.circle(point.x, point.y, 4).fill({ color: this.color, alpha: 0.9 });
    }
}
