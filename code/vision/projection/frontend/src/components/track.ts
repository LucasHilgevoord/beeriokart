import { Graphics, Container, Sprite, Assets, Texture } from 'pixi.js';

export type TrackOptions = {
    x?: number;
    y?: number;
    width: number;
    height: number;
    strokeWidth?: number;
    strokeColor?: number;
    strokeAlpha?: number;
    padding?: number;
};

export class Track {
    public readonly view: Graphics;
    private _x = 0;
    private _y = 0;
    private _w: number;
    private _h: number;

    private strokeWidth: number;
    private strokeColor: number;
    private strokeAlpha: number;
    private padding: number;
    private svgSprite?: Sprite;

    constructor(options: TrackOptions) {
        this._w = options.width;
        this._h = options.height;
        this._x = options.x ?? 0;
        this._y = options.y ?? 0;

        this.strokeWidth = options.strokeWidth ?? 5;
        this.strokeColor = options.strokeColor ?? 0xffffff;
        this.strokeAlpha = options.strokeAlpha ?? 1;
        this.padding = options.padding ?? 0;

        this.view = new Graphics();
        this.view.x = this._x;
        this.view.y = this._y;

        this.redraw();
    }

    private redraw(): void {
        this.view.clear();
        this.view.rect(0, 0, this._w, this._h).stroke({ width: this.strokeWidth, color: this.strokeColor, alpha: this.strokeAlpha });
        this.layoutSvg();
    }

    async setTrackSvg(src: string): Promise<this> {
        const texture = (await Assets.load(src)) as Texture;
        const sprite = new Sprite(texture);
        sprite.anchor.set(0.5);
        this.svgSprite?.destroy();
        this.svgSprite = sprite;
        this.view.addChild(sprite);
        this.layoutSvg();
        return this;
    }

    private layoutSvg(): void {
        if (!this.svgSprite) return;

        const innerW = Math.max(0, this._w - this.strokeWidth - this.padding * 2);
        const innerH = Math.max(0, this._h - this.strokeWidth - this.padding * 2);

        const texW = this.svgSprite.texture.width;
        const texH = this.svgSprite.texture.height;
        if (texW === 0 || texH === 0) return;

        const scale = Math.min(innerW / texW, innerH / texH);
        this.svgSprite.scale.set(scale);

        this.svgSprite.position.set(this._w / 2, this._h / 2);
    }

    public attachTo(parent: Container): this {
        parent.addChild(this.view);
        return this;
    }

    public setPosition(x: number, y: number): this {
        this._x = x; this._y = y;
        this.view.x = x;
        this.view.y = y;
        return this;
    }

    public setSize(width: number, height: number): this {
        this._w = width; 
        this._h = height;
        this.redraw();
        return this;
    }
}
