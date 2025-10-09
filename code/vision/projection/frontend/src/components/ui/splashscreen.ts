import { Graphics, Sprite, Assets, Texture, Ticker } from 'pixi.js';

export type SplashScreenOptions = {
    x?: number; 
    y?: number; 
    width: number; 
    height: number;
    padding?: number;
    imageSrc: string;
    pulseAmplitude?: number; // How much it grows/shrinks
    pulseSpeed?: number;     // How fast it pulses
};

export class SplashScreen {
    public readonly view: Graphics;
    private _x = 0;
    private _y = 0;
    private _w: number;
    private _h: number;
    private padding: number;
    private imageSprite?: Sprite;

    private pulseAmplitude: number;
    private pulseSpeed: number;
    private pulseTime = 0;

    public get width() { return this._w; }
    public get height() { return this._h; }

    constructor(options: SplashScreenOptions) {
        this.view = new Graphics();
        this._w = options.width;
        this._h = options.height;
        this._x = options.x ?? 0;
        this._y = options.y ?? 0;
        this.padding = options.padding ?? 0;

        this.pulseAmplitude = options.pulseAmplitude ?? 0.02; // scale factor
        this.pulseSpeed = options.pulseSpeed ?? 0.001;         // speed of pulsing

        this.setSplashImage(options.imageSrc);
        this.view.position.set(this._x, this._y);
        this.redraw();
    }

    private redraw() {
        this.view.clear();
        this.view.rect(0, 0, this._w, this._h);
        this.layoutImage();
    }

    public async setSplashImage(src: string) {
        const texture = (await Assets.load(src)) as Texture;
        const sprite = new Sprite(texture);
        sprite.anchor.set(0.5);
        this.imageSprite?.destroy();
        this.imageSprite = sprite;
        this.view.addChild(sprite);
        this.layoutImage();
        this.startPulse();
        return this;
    }

    private layoutImage() {
        if (!this.imageSprite) return;

        const innerW = Math.max(0, this._w - this.padding * 2);
        const innerH = Math.max(0, this._h - this.padding * 2);
        const texW = this.imageSprite.texture.width;
        const texH = this.imageSprite.texture.height;

        if (!texW || !texH) return;

        const scale = Math.min(innerW / texW, innerH / texH);
        this.imageSprite.scale.set(scale);

        // Center sprite at 0,0 inside Graphics
        this.imageSprite.position.set(0, 0);
    }

    private startPulse() {
        if (!this.imageSprite) return;

        const ticker = Ticker.shared;
        ticker.add(() => this.updatePulse(ticker.deltaMS));
    }

    private updatePulse(delta: number) {
        if (!this.imageSprite) return;

        this.pulseTime += this.pulseSpeed * delta;
        const scaleOffset = Math.sin(this.pulseTime) * this.pulseAmplitude;

        // Apply pulse to the original scale
        const baseScale = Math.min(
            (this._w - this.padding * 2) / this.imageSprite.texture.width,
            (this._h - this.padding * 2) / this.imageSprite.texture.height
        );
        this.imageSprite.scale.set(baseScale + scaleOffset);
    }

    public setPosition(x: number, y: number) {
        this._x = x;
        this._y = y;
        this.view.position.set(x, y);
        return this;
    }

    public setSize(width: number, height: number) {
        this._w = width;
        this._h = height;
        this.redraw();
        return this;
    }
}
