import { Assets, Graphics, Loader, Sprite, Texture } from "pixi.js";

export type CountdownOptions = {
    x?: number;
    y?: number;
    size: number;
    timerDuration?: number;
};

export class Countdown {
    public readonly gfx: Graphics;
    private timerDuration: number;
    private size: number;
    private textures: Texture[] = [];
    private goTexture!: Texture;

    constructor(options: CountdownOptions) {
        this.gfx = new Graphics();
        this.timerDuration = options.timerDuration ?? 3;
        this.size = options.size;
        this.gfx.position.set(options.x ?? 0, options.y ?? 0);
    }

    private async loadAssets() {
        this.textures = [];
        for (let i = 1; i <= this.timerDuration; i++) {
            const texture = (await Assets.load(
                `assets/objects/countdown/${i}.png`
            )) as Texture;
            this.textures.push(texture);
        }
        this.textures.reverse(); // Start from highest number
        this.goTexture = (await Assets.load(
            "assets/objects/countdown/go.png"
        )) as Texture;
    }

    public async startCountdown() {
        console.log("Starting countdown...");
        await this.loadAssets();

        let index = 0;
        const sprite = new Sprite(this.textures[index]);
        sprite.scale.set(this.size / sprite.width);
        sprite.anchor.set(0.5);
        this.gfx.addChild(sprite);

        const interval = 1000; // 1 second
        const countdownStep = () => {
            index++;

            if (index < this.textures.length) {
                sprite.texture = this.textures[index];
            } else if (index === this.textures.length) {
                sprite.texture = this.goTexture;
            } else {
                this.gfx.removeChild(sprite);
                return;
            }

            setTimeout(countdownStep, interval);
        };

        setTimeout(countdownStep, interval);
    }
}
