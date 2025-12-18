import { Graphics } from "pixi.js";
import { Checkpoint } from "../../models/game_objects/checkpoint";

export class Checkpoints {
    public readonly view: Graphics;

    private lineColor: number = 0x00FFFF;
    private lineWidth: number = 5;
    private lineAlpha: number = 1;

    constructor(checkpoints: Checkpoint[]) {
        this.view = new Graphics();
        console.log("Creating checkpoints")
        this.view.visible = false;
        this.drawAllCheckpoints(checkpoints);
    }

    public toggle(): void {
        this.view.visible = !this.view.visible;
    }

    
    private drawAllCheckpoints(checkpoints: Checkpoint[]) {
        this.view.clear();
        checkpoints.forEach((checkpoint) => {
            this.drawCheckpoint(checkpoint);
        });
    }

    private drawCheckpoint(checkpoint: Checkpoint) {
        this.view.moveTo(checkpoint.lineStart.x, checkpoint.lineStart.y)
        .lineTo(checkpoint.lineEnd.x, checkpoint.lineEnd.y)
        .stroke({
            width: this.lineWidth,
            color: this.lineColor,
            alpha: this.lineAlpha
        });
    }
}
