import { BaseLayer } from "./baseLayer";
import { Track } from "../components/ui/track";
import { ObjectService } from "../services/objects/objectService";

export class CircuitLayer extends BaseLayer {
    private track?: Track;
    public get Track () { return this.track; }

    public readonly objects = new ObjectService();

    constructor() {
        super();
        this.createTrack();
        this.container.addChild(this.objects.container);
    }

    public createTrack() {
        // Start with an empty track, will be set later via calibration or manually
        this.track = new Track({ width: 0, height: 0, padding: 0 }, "/assets/tracks/");

        // Add at the bottom layer (So the objects are above it)
        this.container.addChildAt(this.track.view, 0);
    }

    public screenToCircuit(px: number, py: number) { 
        return { x: px - this._x, y: py - this._y }; 
    }

    public circuitToScreen(cx: number, cy: number) { 
        return { x: cx + this._x, y: cy + this._y }; 
    }

    protected redraw() {
        super.redraw();
    }
    
    public getCorners(): {x: number, y: number}[] {
       return this.track?.getCorners().map(({ x, y }) => this.circuitToScreen(x, y)) ?? [];
    }

    public changeTrack(id: number, svg: string) {
        this.track?.changeTrack(id, svg);
    }
}