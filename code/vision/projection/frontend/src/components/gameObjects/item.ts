import { Assets, Graphics, Sprite, Texture } from "pixi.js";
import { GameObject } from "./gameObject";
import { Item as ItemData } from "../../models/game_objects/item";

export class Item extends GameObject {
    private sprite: Sprite;
    private size: number = 50

    constructor(data: ItemData) {
        super(data.id);

        this.sprite = new Sprite();
        this.container.addChild(this.sprite);

        this.drawItem(data.typeId);
        this.setPosition(data.position);

        // TODO: Create animation for items that have one
        // See if an spritesheet asset for this id exists then create animation?
    }

    private drawItem(itemId: number) {
        const texturePath = `/assets/objects/items/${itemId}.png`;
        const texture = Assets.get(texturePath) as Texture;

        if (!texture) {
            console.error(`Item texture not found: ${texturePath}`);
            return;
        }

        this.sprite.texture = texture;

        const scale = Math.min(this.size / texture.width, this.size / texture.height);
        this.sprite.scale.set(scale);

        this.sprite.anchor.set(0.5);
        this.sprite.x = 0;
        this.sprite.y = 0;
    }

    public update(data: ItemData) {
        this.setPosition(data.position);
        // DO NOT redraw the sprite (item type never changes)
    }
}
