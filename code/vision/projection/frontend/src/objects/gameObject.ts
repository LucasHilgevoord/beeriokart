import { Container } from "pixi.js";
import type { Vec2 } from "./types";

export abstract class GameObject {
    public readonly container = new Container();
    constructor(public readonly id: number) { }

    public setPosition(p: Vec2) {
        this.container.position.set(p.x, p.y);
    }

    public setRotationDeg(deg: number) {
        this.container.rotation = (deg * Math.PI) / 180;
    }

    public destroy() {
        this.container.destroy({ children: true });
    }

    public update(deltatime: number) {
        // Override
    }
}
