import { Vec2 } from "../utils";

export type Checkpoint = {
    id: number;
    position: Vec2
    lineStart: Vec2
    lineEnd: Vec2,
    width: number
};