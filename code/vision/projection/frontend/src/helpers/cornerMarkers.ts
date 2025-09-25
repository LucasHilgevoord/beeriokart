import { arucoMarkerMatrix } from 'aruco-marker';
import { Application, Graphics, Sprite, Texture } from 'pixi.js';
type Corner = { x: number; y: number; };
export class CornerMarkers {
    private app: Application;
    private size: number;
    private squares: Sprite[] = [];
    private corners: Corner[];
    constructor(app: Application, size = 40, corners: Corner[]) {
        this.app = app;
        this.size = size;
        this.corners = corners;
    }

    public async create(): Promise<void> {
        this.destroy();

        for (const [index, { x, y }] of this.corners.entries()) {
            const sprite = new Sprite(this.createArucoTexture(index, this.size));
            sprite.anchor.set(0.5);
            sprite.x = x;
            sprite.y = y;
            sprite.width = this.size;
            sprite.height = this.size;
            
            this.app.stage.addChild(sprite);
            this.squares.push(sprite);
        }
    }

    private createArucoTexture(id: number, size: number): Texture {
        const matrix: number[][] = arucoMarkerMatrix(id); // 5x5 array
        const matrixSize = matrix.length;
        
        // Border sizes in cells
        const innerBorderCells = 1;
        const outerBorderCells = 0.5;

        // Total cells including borders
        const totalCells = matrixSize + 2 * innerBorderCells + 2 * outerBorderCells;
        const cellSize = size / totalCells;

        // Draw background color white
        const gfx = new Graphics().rect(0, 0, size, size).fill(0xffffff);

        // Draw inner black border (around marker)
        const innerBorderStart = outerBorderCells * cellSize;
        const innerBorderSize = (matrixSize + 2 * innerBorderCells) * cellSize;
        gfx.rect(innerBorderStart, innerBorderStart, innerBorderSize, innerBorderSize).fill(0x000000);

        // Draw the 5x5 marker
        const markerStart = (outerBorderCells + innerBorderCells) * cellSize;
        for (let row = 0; row < matrixSize; row++) {
            for (let col = 0; col < matrixSize; col++) {
                const x = markerStart + col * cellSize;
                const y = markerStart + row * cellSize;
                gfx.rect(x, y, cellSize, cellSize).fill(matrix[col][row] ? 0xffffff : 0x000000);
            }
        }

        return this.app.renderer.generateTexture(gfx);
    }



    public updateCorners(corners: Corner[]) {
        this.corners = corners;

        corners.forEach(({ x, y }, index) => {
            const square = this.squares[index];
            square.x = x;
            square.y = y;
        });
    }
    
    public destroy(): void {
        this.squares.forEach(sq => sq.destroy());
        this.squares = [];
    }
}