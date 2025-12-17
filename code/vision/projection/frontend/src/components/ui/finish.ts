import { Assets, Graphics, Sprite, Texture } from "pixi.js";

export class Finish {
    public readonly gfx: Graphics;
    private sprite!: Sprite;

    constructor(position: { x: number; y: number }) {
        this.gfx = new Graphics();
        this.gfx.position.set(position.x, position.y);

        this.sprite = new Sprite();
        this.sprite.visible = false;
        this.sprite.anchor.set(0.5);

        const finishedTexture = Assets.get(
            "/assets/objects/placements/finish.png"
        ) as Texture;

        this.sprite.texture = finishedTexture;
        this.gfx.addChild(this.sprite);
    }

    public async showFinish() {
        console.log("Showing finish...");

        this.sprite.visible = true;
        this.sprite.scale.set(0);

        const duration = 3000;
        const startTime = Date.now();

        const zoomInEnd = 0.25;
        const pulseEnd = 0.85;
        const maxScale = 1.1;
        const pulseAmplitude = 0.08;
        const pulseCount = 2;

        const animate = () => {
            const elapsed = Date.now() - startTime;
            const progress = Math.min(elapsed / duration, 1);

            if (progress < zoomInEnd) {
                const t = progress / zoomInEnd;
                this.sprite.scale.set(maxScale * t);
            }
            else if (progress < pulseEnd) {
                const t = (progress - zoomInEnd) / (pulseEnd - zoomInEnd);
                const pulse =
                    Math.sin(t * Math.PI * 2 * pulseCount) * pulseAmplitude;
                this.sprite.scale.set(maxScale + pulse);
            }
            else {
                const t = (progress - pulseEnd) / (1 - pulseEnd);
                this.sprite.scale.set(maxScale * (1 - t));
            }

            if (progress < 1) {
                requestAnimationFrame(animate);
            } else {
                this.sprite.visible = false;
            }
        };

        requestAnimationFrame(animate);
    }
}
