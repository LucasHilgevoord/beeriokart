import { Graphics } from "pixi.js";
import { Vec2 } from "../../models/utils";
import { Checkpoint } from "../../models/game_objects/checkpoint";

export class FinishLine {
    public readonly view: Graphics = new Graphics();
    private rectangle: Graphics = new Graphics();
    private lineStart?: Vec2;
    private lineEnd?: Vec2;
    private rectThickness: number = 100;
    private numCols: number = 3;

    constructor(checkpoint: Checkpoint) {
        this.lineStart = checkpoint.lineStart;
        this.lineEnd = checkpoint.lineEnd;

        this.view.addChild(this.rectangle);
    }

    public drawFinishLine()
    {
        this.rectangle.clear();
        if (!this.lineStart || !this.lineEnd) return;
        
        // IMPORTANT: We are assuming the finish line is straight and not angled
        const isHorizontal = this.lineStart.y === this.lineEnd.y;
        const corner1 = isHorizontal 
            ? { x: this.lineStart.x, y: this.lineStart.y - this.rectThickness / 2 } 
            : { x: this.lineStart.x - this.rectThickness / 2, y: this.lineStart.y };
        const corner2 = isHorizontal 
            ? { x: this.lineEnd.x, y: this.lineStart.y + this.rectThickness / 2 } 
            : { x: this.lineStart.x + this.rectThickness / 2, y: this.lineEnd.y };

        const x = Math.min(corner1.x, corner2.x);
        const y = Math.min(corner1.y, corner2.y);
        const width = Math.abs(corner2.x - corner1.x); 
        const height = Math.abs(corner2.y - corner1.y);

        // Dynamically calculate the amount of rows needed to fill rectangle
        const minSquares = this.numCols;
        let numRows: number, numCols: number;
        if (isHorizontal) {
            numCols = Math.max(Math.floor(width / (height / minSquares)), 1);
            numRows = Math.max(minSquares, 1);
        } else {
            numRows = Math.max(Math.floor(height / (width / minSquares)), 1);
            numCols = Math.max(minSquares, 1);
        }

        const squareWidth = width / numCols;
        const squareHeight = height / numRows;
        const squareSize = Math.min(squareWidth, squareHeight);

        const offsetX = x + (width - squareSize * numCols) / 2;
        const offsetY = y + (height - squareSize * numRows) / 2;

        for (let row = 0; row < numRows; row++) {
            for (let col = 0; col < numCols; col++) {
                const isBlack = (row + col) % 2 === 0;

                this.rectangle.rect(
                    offsetX + col * squareSize,
                    offsetY + row * squareSize,
                    squareSize,
                    squareSize
                ).fill(isBlack ? 0x000000 : 0x949494);
            }
        }
    }
}
