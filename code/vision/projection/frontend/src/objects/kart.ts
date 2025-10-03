import { Graphics} from "pixi.js";
import { GameObject } from "./gameObject";
import type { KartData } from "./types";

export class Kart extends GameObject {
    public readonly playerId: number;

    constructor(data: KartData) {
        super(data.id);
        this.playerId = data.playerId;

        const gfx = new Graphics();
        gfx.circle(0, 0, 15).fill(0xff4444).stroke({ width: 2, color: 0xffffff });
        this.container.addChild(gfx);

        this.setPosition(data.position);
        this.setRotationDeg(data.rotation);
    }

    public update(data: KartData) {
        this.setPosition(data.position);
        this.setRotationDeg(data.rotation);
    }
}
