import { AnimatedSprite, Assets } from "pixi.js";
import { GameObject } from "./gameObject";
import { Itembox as ItemboxData} from "../../models/game_objects/itembox";

export class Itembox extends GameObject {
    private anim?: AnimatedSprite;

    constructor(data: ItemboxData) {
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
    
    public setVisibility(isVisible: boolean) {
        this.container.visible = isVisible;
    }

    public update(data: ItemboxData) {
        this.setPosition(data.position);
        this.setVisibility(data.isActive)
    }
}
