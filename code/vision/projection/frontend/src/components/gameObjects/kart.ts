import { Graphics} from "pixi.js";
import { GameObject } from "./gameObject";
import { Kart as KartData} from "../../models/game_objects/kart"
import { Vec2 } from "../../models/utils";

export class Kart extends GameObject {
    private kartGfx: Graphics;
    private lineGfx: Graphics;

    private kartSize: number = 30;
    private kartBorderWidth: number = 2;
    private kartAlpha: number = 0.5;

    private lineColor: number = 0xFF0000;
    private lineWidth: number = 3;
    private lineAlpha: number = 0.5;

    constructor(data: KartData) {
        super(data.id);

        this.kartGfx = new Graphics();
        this.lineGfx = new Graphics();

        this.container.addChild(this.lineGfx);
        this.container.addChild(this.kartGfx);

        this.drawKart(data);
        this.setPosition(data.position);
    }

    private drawKart(data: KartData) {
        const playerColor = this.getPlayerColor(data.id)
        const color = data.isOutOfBounds ? 0xFF0000 : playerColor;
        this.kartGfx.clear()
                    .circle(0, 0, this.kartSize)
                    .stroke({ 
                        width: this.kartBorderWidth, 
                        color: color, 
                        alpha: this.kartAlpha 
                    });
    }

    // Draws a line from the kart position to the last checkpoint when out of bounds for recovery purposes
    private drawRecoveryLine(outOfBounds: boolean, checkpointPos: Vec2) {
        this.lineGfx.clear();
        if (!outOfBounds || !checkpointPos) return;

        const localX = checkpointPos.x - this.container.x;
        const localY = checkpointPos.y - this.container.y;
        this.lineGfx.moveTo(0, 0)
                    .lineTo(localX, localY)
                    .stroke({ 
                        width: this.lineWidth, 
                        color: this.lineColor, 
                        alpha: this.lineAlpha 
                    });
    }

    public update(data: KartData) {
        this.setPosition(data.position);
        this.drawKart(data);
        this.drawRecoveryLine(data.isOutOfBounds, data.currentCheckpointPos);
    }

    private getPlayerColor(playerId: number)
    {
        switch(playerId){
            case 0:
                return 0x00FF00 // Green
            case 1:
                return 0x6666FF // Blue
            case 2:
                return 0xFFFF00 // Yellow
            case 3: 
                return 0xFF00FF // Magenta
            default:
                return 0xFFFFFF
        }
    }
}
