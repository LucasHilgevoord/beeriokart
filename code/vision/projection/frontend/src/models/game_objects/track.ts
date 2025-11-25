import { Vec2 } from "../utils";

export type Track = {
    id: number;
    name: string;
    svg: string;
    playerStartPositions: Vec2[];
    playerCardPositions: Vec2[];
};