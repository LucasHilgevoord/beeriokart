import { Vec2 } from "../utils";
import { Checkpoint } from "./checkpoint";

export type Track = {
    id: number;
    name: string;
    svg: string;
    playerStartPositions: Vec2[];
    playerCardPositions: Vec2[];
    checkpoints: Checkpoint[];
};