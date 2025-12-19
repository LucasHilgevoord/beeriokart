import { Assets, Graphics, Sprite, Texture, Text } from 'pixi.js';
import { GameObject } from './gameObject';
import { Player } from '../../models/game_objects/player';
import { Vec2 } from '../../models/utils';

export class PlayerCard extends GameObject {
    public readonly gfx: Graphics;
    private itemBox: Graphics;

    private itemSprite: Sprite;
    private placementSprite: Sprite;
    private playerText: Text;
    private lapText: Text;
    private finishedIcon: Sprite;
    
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
    private currentLap: number = -1;
    private currentPlacement: number = -1;
    private currentItemId: number | null = null;
    public isFinished: boolean = false;

    constructor(data: Player, position: Vec2, maxLap: number) {
        super(data.id);
        this.gfx = new Graphics();
        this.itemBox = new Graphics();

        this.itemSprite = new Sprite();
        this.itemBox.addChild(this.itemSprite);

        this.placementSprite = new Sprite();
        this.gfx.addChild(this.placementSprite);

        this.playerText = new Text({
            text: `Player #${data.id + 1}`,
            style: {
                fontSize: this.fontSize,
                fill: this.textColor,
            },
        });
        this.playerText.x = -this.width / 2 + this.padding;
        this.playerText.y = -this.height / 2 + this.padding;
        
        this.gfx.addChild(this.playerText);

        this.lapText = new Text({
            text: "",
            style: {
                fontSize: this.fontSize,
                fill: this.textColor,
            },
        });
        this.gfx.addChild(this.lapText);

        this.finishedIcon = new Sprite();
        const finishedTexture = Assets.get('/assets/objects/placements/finish-small.png') as Texture;
        this.finishedIcon.texture = finishedTexture;
        this.finishedIcon.anchor.set(0.5, 0.5);
        this.finishedIcon.visible = false;
        this.gfx.addChild(this.finishedIcon);

        this.gfx.addChild(this.itemBox);
        this.container.addChild(this.gfx);
        this.maxLap = maxLap;

        this.drawCardBorder();
        if (data.id >= 2) {
            this.flipCard();
        }

        this.update(data);
        this.setPosition(position);
    }

    private drawCardBorder() {
        this.gfx
            .roundRect(-this.width / 2, -this.height / 2, this.width, this.height, this.radius)
            .fill(this.fillColor)
            .stroke({ width: 2, color: this.borderColor });

        this.itemBox
            .roundRect(0, 0, this.boxSize, this.boxSize, this.boxRadius)
            .stroke({ width: 2, color: this.borderColor });
        
        this.itemBox.x = this.boxX;
        this.itemBox.y = this.boxY;
    }

    private drawLapText(data: Player) {    
        if (data.currentLap === this.currentLap) return;
        this.currentLap = data.currentLap;

        this.lapText.text = `Lap: ${data.currentLap}/${this.maxLap}`;
        this.lapText.x = -this.width / 2 + this.padding;
        this.lapText.y = -this.height / 2 + this.padding + 30;
    }

    private drawItemIcon(itemId: number | null) {
        if (itemId === this.currentItemId) return;
        this.currentItemId = itemId;

        if (itemId == null) {
            this.itemSprite.visible = false;
            return;
        }

        const texturePath = `/assets/objects/items/${itemId}.png`
        const texture = Assets.get(texturePath) as Texture;
        if (!texture) {
            this.itemSprite.visible = false;
            console.error(`Item texture couldn't be found: ${texturePath}`)
            return;
        }

        this.itemSprite.visible = true;
        this.itemSprite.texture = texture;

        const maxSize = this.boxSize - this.padding * 2;
        const scale = Math.min(maxSize / texture.width, maxSize / texture.height);
        this.itemSprite.scale.set(scale);

        this.itemSprite.x = (this.boxSize - this.itemSprite.width) / 2;
        this.itemSprite.y = (this.boxSize - this.itemSprite.height) / 2;
    }

    private drawPlacement(placement: number) {
        if (placement === this.currentPlacement || placement == null) return;
        this.currentPlacement = placement;

        // if (placement < 0 || placement > 3) {
        //     this.placementSprite.visible = false;
        //     console.error(`Player placement is invalid: ${placement}`)
        //     return;
        // }

        const texturePath = `/assets/objects/placements/${placement}.png`
        const texture = Assets.get(texturePath) as Texture;
        if (!texture) {
            this.placementSprite.visible = false;
            console.error(`Placement texture couldn't be found: ${texturePath}`)
            return;
        }

        this.placementSprite.visible = true;
        this.placementSprite.texture = texture;

        const scale = this.placementSize / 130;
        this.placementSprite.scale.set(scale);

        this.placementSprite.x = this.placementX;
        this.placementSprite.y = this.placementY;
    }

    public drawFinishedIcon() {
        this.lapText.visible = false;
        this.finishedIcon.visible = true;
        this.itemBox.visible = false;
        this.itemSprite.visible = false;
        this.isFinished = true;
    }   

    private flipCard() {
        this.container.scale.y = -1;
        this.container.scale.x = -1;
    }

    public resetCard() {
        this.isFinished = false;
        this.lapText.visible = true;
        this.finishedIcon.visible = false;
        this.itemBox.visible = true;
    }

    public update(data: Player) {
        this.drawLapText(data);
        this.drawItemIcon(data.itemInventory[0]);
        this.drawPlacement(data.currentPlacement);
    }
}
