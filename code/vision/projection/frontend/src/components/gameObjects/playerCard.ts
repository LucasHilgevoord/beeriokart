import { Assets, Graphics, Sprite, Texture } from 'pixi.js';
import { GameObject } from './gameObject';
import { Player } from '../../models/game_objects/player';
import { Vec2 } from '../../models/utils';
import { Text } from 'pixi.js';

export class PlayerCard extends GameObject {
    public readonly gfx: Graphics;
    
    // Card styling
    private width = 350;
    private height = 140;
    private radius = 10;
    private fillColor = 0x000000;
    private borderColor = 0xFFFFFF;
    private textColor = 0xffffff;
    private fontSize = 24;
    private padding = 10;
    
    // Item box styling
    private boxSize = 75;
    private boxRadius = 8;
    private boxPadding = 20;
    private boxX = this.width / 2 - this.boxSize - this.boxPadding;
    private boxY = -this.boxSize / 2;
    
    // Placement icon styling
    private placementSize = 60;
    private placementY = this.height / 2 - this.placementSize - this.padding;
    private placementX = -this.width / 2 + this.padding;

    private maxLap: number;

    constructor(data: Player, position: Vec2, maxLap: number) {
        super(data.id);
        console.log("Creating PlayerCard for Player ID:", data.id);
        this.gfx = new Graphics();
        this.container.addChild(this.gfx);
        this.maxLap = maxLap;

        this.drawPlayerCard(data);
        this.setPosition(position);
    }

    private drawPlayerCard(data: Player) {
        this.gfx.clear();

        this.drawCardBorder();
        this.drawText(data);
        this.drawItemIcon(data.itemInventory[0]);
        this.drawPlacement(data.currentPlacement);

        if (data.id >= 3) {
            this.flipCard()
        }
    }

    private drawCardBorder() {
        this.gfx
            .roundRect(-this.width/2, -this.height/2, this.width, this.height, this.radius)
            .fill(this.fillColor)
            .stroke({ width: 2, color: this.borderColor });
    }

    private drawText(data: Player) {    
        //TODO: Add total lap count dynamically
        const text = new Text({
            text: `Player #${data.id}\nLap: ${data.currentLap}/${this.maxLap}`,
            style: {
                fontSize: this.fontSize,
                fill: this.textColor,
            },
            anchor: 0,
        });
        text.x = -this.width / 2 + this.padding;
        text.y = -this.height / 2 + this.padding;
        this.gfx.addChild(text);
    }

    private async drawItemIcon(itemId: number | null) {
        const box = new Graphics();
        box.roundRect(0, 0, this.boxSize, this.boxSize, this.boxRadius)
            .stroke({ width: 2, color: this.borderColor });
        
        box.x = this.boxX;
        box.y = this.boxY;
        this.gfx.addChild(box);

        if (itemId !== null && itemId !== 0) {
            const texture = (await Assets.load(`/assets/objects/items/${itemId}.png`)) as Texture;
            const sprite = new Sprite(texture);

            // Scale sprite proportionally to fit inside the box
            const maxSize = this.boxSize - this.padding * 2;
            const scale = Math.min(maxSize / sprite.width, maxSize / sprite.height);
            sprite.width = sprite.width * scale;
            sprite.height = sprite.height * scale;

            // Position sprite relative to box
            sprite.x = (this.boxSize - sprite.width) / 2;
            sprite.y = (this.boxSize - sprite.height) / 2;

            // Add sprite as child of the box
            box.addChild(sprite);
        }
    }

    private async drawPlacement(placement: number) {
        // Load the 130x130 texture
        const texture = (await Assets.load(`/assets/objects/placements/${placement}.png`)) as Texture;
        const sprite = new Sprite(texture);
        const scale = this.placementSize / 130;
        sprite.scale.set(scale);

        sprite.x = this.placementX;
        sprite.y = this.placementY;
        this.gfx.addChild(sprite);
    }

    private flipCard() {
        this.container.scale.y = -1;
        this.container.scale.x = -1;
    }

    public update(data: Player) {
        this.drawPlayerCard(data);
    }
}
