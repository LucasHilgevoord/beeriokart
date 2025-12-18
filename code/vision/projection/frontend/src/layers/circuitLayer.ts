import { BaseLayer } from "./baseLayer";
import { Track } from "../components/ui/track";
import { FinishLine } from "../components/ui/finishLine";
import { Track as TrackData } from "../models/game_objects/track";
import { Checkpoint } from "../models/game_objects/checkpoint";
import { Checkpoints } from "../components/ui/checkpoints";
export class CircuitLayer extends BaseLayer {
    private track?: Track;
    private finishLine?: FinishLine;
    private checkpoints?: Checkpoints;
    public get Track () { return this.track; }

    constructor() {
        super();
        this.createTrack();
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
    
    public drawFinish(trackData: TrackData)
    {
        if(!this.finishLine) {
            const finishLine: Checkpoint = trackData.checkpoints[0];
            this.finishLine = new FinishLine(finishLine);
            this.container.addChildAt(this.finishLine.view, 0);
        }
        this.finishLine.drawFinishLine();
    }

    public drawCheckpoints(checkpoints: Checkpoint[]) { 
        this.checkpoints = new Checkpoints(checkpoints) 
        this.container.addChildAt(this.checkpoints.view, 1);
    }

    public toggleCheckpoints() { this.checkpoints?.toggle() };
}