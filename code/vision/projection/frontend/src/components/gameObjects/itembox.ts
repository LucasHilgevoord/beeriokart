import { AnimatedSprite, Assets } from "pixi.js";
import { GameObject } from "./gameObject";
import type { ItemBoxData } from "./types";

export class ItemBox extends GameObject {
    private anim?: AnimatedSprite;

    constructor(data: ItemBoxData) {
        super(data.id);

        this.setPosition(data.position);
        this.createAnimation();
        this.container.visible = true;
    }

    private async createAnimation() {
        const sheet = Assets.cache.get('/assets/objects/itembox/itembox-spritesheet.json').data.animations;
        this.anim = AnimatedSprite.fromFrames(sheet["idle"]);
        this.anim.animationSpeed = 25 / 60;
        this.anim.scale = 0.5;
        this.container.addChild(this.anim);
        this.anim.play();
    }
    
    public update(data: ItemBoxData) {
        this.setPosition(data.position);
    }

    public pickup() {
        this.container.visible = false;
    }

    public revive() {
        this.container.visible = true;
    }
}
