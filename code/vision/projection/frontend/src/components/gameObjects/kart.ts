import { Graphics} from "pixi.js";
import { GameObject } from "./gameObject";
import type { KartData } from "./types";

export class Kart extends GameObject {
    public readonly playerId: number;
    private gfx: Graphics;

    constructor(data: KartData) {
        super(data.id);
        this.playerId = data.playerId;

        console.log(data);

        this.gfx = new Graphics();
        this.container.addChild(this.gfx);

        this.drawKart(data);

        this.setPosition(data.position);
        this.setRotationDeg(data.rotation);
    }

    private drawKart(data: KartData) {
        this.gfx.clear(); // clear previous drawing

        const color = data.isOutOfBounds ? 0xFF0000 : 0x00FF00; // red if out, green if in bounds
        this.gfx.circle(0, 0, 80).fill(0x000000).stroke({ width: 2, color: color});
        
    }

    public update(data: KartData) {
        this.setPosition(data.position);
        this.setRotationDeg(data.rotation);

        this.drawKart(data);
    }
}
