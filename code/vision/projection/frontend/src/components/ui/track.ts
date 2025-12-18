import { Graphics, Sprite, Assets, Texture, Container } from 'pixi.js';

export type TrackOptions = {
    x?: number;
    y?: number;
    width: number;
    height: number;
    padding?: number;
};

export class Track {
    public readonly view: Graphics = new Graphics();
    private _x = 0;
    private _y = 0;
    private _w: number;
    private _h: number;
    private padding: number;
    private svgSprite?: Sprite;
    private trackId?: number;
    private trackDirectory: string;
    private startGridContainer?: Container;
    private startTexture?: Texture;

    public get width() { return this._w; }
    public get height() { return this._h; }

    constructor(options: TrackOptions, trackDirectory: string) {
        this._w = options.width;
        this._h = options.height;
        this._x = options.x ?? 0;
        this._y = options.y ?? 0;
        this.trackDirectory = trackDirectory;

        this.padding = options.padding ?? 0;

        this.view.position.set(this._x, this._y);
        this.redraw();
    }

    private redraw() {
        this.view.clear();
        this.view.rect(0, 0, this._w, this._h);
        this.layoutSvg();
    }

    public async setTrack(id: number, svg: string) {
        const sprite = await this.changeTrack(id, svg);
        this.layoutSvg();
        return this;
    }

    public async changeTrack(id: number, svg: string) {
        this.trackId = id;
        console.log("Loading in track {" + id + "}: " + this.trackDirectory + svg)

        const texture = (await Assets.load(this.trackDirectory + svg)) as Texture;
        if (!this.svgSprite) {
            this.svgSprite = new Sprite(texture);
            this.svgSprite.anchor.set(0.5);
            this.view.addChild(this.svgSprite);
            this.startGridContainer ??= new Container();
            this.view.addChild(this.startGridContainer);
        } else {
            this.svgSprite.texture = texture;
        }

        this.layoutSvg();
    }

    public async drawStartGrid(positions: { x: number; y: number }[] = []) {
        if (!positions.length) return;

        this.startGridContainer ??= new Container();
        this.view.addChild(this.startGridContainer);
        this.startGridContainer.removeChildren();
        this.startTexture ??= await Assets.load('/assets/tracks/starting_grid.svg') as Texture;

        const size = 148;
        const scale = size / (this.startTexture.width || size);

        for (const { x, y } of positions) {
            const sprite = new Sprite(this.startTexture);
            sprite.anchor.set(0.4);
            sprite.position.set(x, y);
            sprite.scale.set(scale);
            this.startGridContainer.addChild(sprite);
        }
    }


    private layoutSvg() {
        if (!this.svgSprite)
            return;

        const innerW = Math.max(0, this._w - this.padding * 2);
        const innerH = Math.max(0, this._h - this.padding * 2);
        const texW = this.svgSprite.texture.width;
        const texH = this.svgSprite.texture.height;
        if (!texW || !texH)
            console.error("Unable to get texture dimensions")

        const scale = Math.min(innerW / texW, innerH / texH);
        this.svgSprite.scale.set(scale);
        this.svgSprite.position.set(this._w / 2, this._h / 2);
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

    public getCorners(): { x: number, y: number }[] {
        return [
            { x: this._x, y: this._y }, // top-left
            { x: this._x + this._w, y: this._y }, // top-right
            { x: this._x + this._w, y: this._y + this._h }, // bottom-right
            { x: this._x, y: this._y + this._h }, // bottom-left
        ];
    }
}
