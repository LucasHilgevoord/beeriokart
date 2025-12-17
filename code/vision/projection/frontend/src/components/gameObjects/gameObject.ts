import { Container } from "pixi.js";
import { Vec2 } from "../../models/utils";

export abstract class GameObject {
    public readonly container = new Container();
    constructor(public readonly id: number) { }

    public setPosition(p: Vec2) {
        if (p === undefined || p.x === undefined || p.y === undefined) {
            console.log("Invalid position provided:", p);
            return;
        }
        this.container.position.set(p.x, p.y);
    }

    public setRotationDeg(deg: number) {
        this.container.rotation = (deg * Math.PI) / 180;
    }

    public destroy() {
        this.container.destroy({ children: true });
    }

    public update(data: any): void {};
}
