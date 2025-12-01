import { Vec2 } from "../utils";

export type Kart = {
    id: number;
    position: Vec2;
    isOutOfBounds: boolean;
    currentCheckpointPos: Vec2;
};