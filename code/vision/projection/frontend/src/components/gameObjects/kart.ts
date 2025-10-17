import { Graphics} from "pixi.js";
import { GameObject } from "./gameObject";
import type { KartData } from "./types";

export class Kart extends GameObject {
    public readonly playerId: number;

    constructor(data: KartData) {
        super(data.id);
        this.playerId = data.playerId;

        console.log(data);

        const gfx = new Graphics();
        // let numberToHex = data.color.toString(16);
        gfx.circle(0, 0, 80).fill(0x000000).stroke({ width: 2, color: 0xFF0000});
        this.container.addChild(gfx);

        this.setPosition(data.position);
        this.setRotationDeg(data.rotation);
    }

    public update(data: KartData) {
        this.setPosition(data.position);
        this.setRotationDeg(data.rotation);
    }
}
