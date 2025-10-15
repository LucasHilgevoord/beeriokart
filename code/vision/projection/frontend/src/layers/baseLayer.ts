import { Container, Graphics } from "pixi.js";
import { SplashScreen } from "../components/ui/splashscreen";

export class BaseLayer {
    protected _w = 0; 
    protected _h = 0; 
    protected _x = 0; 
    protected _y = 0;
    public get rect() { 
        return { x: this._x, y: this._y, width: this._w, height: this._h }; 
    }
    public readonly container = new Container();

    public showDebug = false;
    protected debugGfx = new Graphics();
    protected debugBorderColor = 0x2ee6a6;
    private border = { width: 2, color: this.debugBorderColor, alpha: 0.8 };
    private splashScreen?: SplashScreen;

    constructor() {
        if (this.showDebug)
            this.container.addChild(this.debugGfx);
    }

    public setPosition(x: number, y: number) {
        this._x = x; this._y = y;
        this.container.position.set(x, y);
        this.redraw();
    }

    public setSize(w: number, h: number) {
        this._w = w;
        this._h = h;
        this.redraw();
    }
    
    protected redraw(){
        if (this.showDebug && this.debugGfx != null) {
            this.debugGfx.clear();
            this.debugGfx.rect(0, 0, this._w, this._h).stroke(this.border).fill({ color: this.debugBorderColor, alpha: 0.1 });
        }
    }
}
