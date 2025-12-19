import { Assets, Graphics, Sprite, Texture } from "pixi.js";

export class Finish {
    public readonly gfx: Graphics;
    private sprite!: Sprite;

    private rafId: number | null = null;
    private animToken = 0;

    constructor(position: { x: number; y: number }) {
        this.gfx = new Graphics();
        this.gfx.position.set(position.x, position.y);

        this.sprite = new Sprite();
        this.sprite.visible = false;
        this.sprite.anchor.set(0.5);

        const finishedTexture = Assets.get("/assets/objects/placements/finish.png") as Texture;
        this.sprite.texture = finishedTexture;
        this.gfx.addChild(this.sprite);
    }

    private easeOutElastic(t: number): number {
        const c4 = (2 * Math.PI) / 3;
        if (t === 0) return 0;
        if (t === 1) return 1;
        return Math.pow(2, -10 * t) * Math.sin((t * 10 - 0.75) * c4) + 1;
    }

    private easeInOutCubic(t: number): number {
        return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
    }

    public async showFinish() {
        if (this.rafId !== null) cancelAnimationFrame(this.rafId);
        const token = ++this.animToken;

        this.sprite.visible = true;
        this.sprite.scale.set(0);

        const duration = 3000;
        const startTime = performance.now();

        const zoomInEnd = 0.35;
        const holdEnd = 0.80;
        const maxScale = 1.1;

        const animate = () => {
            if (token !== this.animToken) return;

            const elapsed = performance.now() - startTime;
            const progress = Math.min(elapsed / duration, 1);

            if (progress < zoomInEnd) {
                const t = progress / zoomInEnd;
                const eased = this.easeOutElastic(t);
                const scale = Math.min(maxScale * eased, maxScale * 1.25);
                this.sprite.scale.set(scale);
            } else if (progress < holdEnd) {
                this.sprite.scale.set(maxScale);
            } else {
                const t = (progress - holdEnd) / (1 - holdEnd);
                const eased = this.easeInOutCubic(t);
                this.sprite.scale.set(maxScale * (1 - eased));
            }

            if (progress < 1) {
                this.rafId = requestAnimationFrame(animate);
            } else {
                this.rafId = null;
                this.sprite.visible = false;
            }
        };

        this.rafId = requestAnimationFrame(animate);
    }
}
