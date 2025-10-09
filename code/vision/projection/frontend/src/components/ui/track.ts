import { Graphics, Sprite, Assets, Texture } from 'pixi.js';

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
    private tracks = ["circuit-00.svg", "circuit-01.svg"];
    private trackDirectory: string;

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

    public async setTrack(id: number) {
        this.trackId = id;
        console.log(this.trackDirectory + this.tracks[id].toString())
        const texture = (await Assets.load(this.trackDirectory + this.tracks[id].toString())) as Texture;
        const sprite = new Sprite(texture);
        sprite.anchor.set(0.5, 0.5);
        this.svgSprite?.destroy();
        this.svgSprite = sprite;
        this.view.addChild(sprite);
        this.layoutSvg();
        return this;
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

    public nextTrack() {
        if (this.trackId === undefined) return;
        const nextId = (this.trackId + 1) % this.tracks.length;
        console.log(nextId)
        this.setTrack(nextId);
    }

    public getCorners(): {x: number, y: number}[] {
        return [
            { x: this._x, y: this._y }, // top-left
            { x: this._x + this._w, y: this._y }, // top-right
            { x: this._x, y: this._y + this._h }, // bottom-left
            { x: this._x + this._w, y: this._y + this._h }, // bottom-right
        ];
    }
}
