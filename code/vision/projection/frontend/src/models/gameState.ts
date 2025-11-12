import { Itembox } from "./game_objects/itembox";
import { Kart } from "./game_objects/kart";
import { ProjectorResolution } from "./game_objects/projector";
import { Track } from "./game_objects/track";

export type GameState = {
    projectorResolution: ProjectorResolution;
    track: Track;
    karts: Record<number, Kart>;
    itemboxes: Record<number, Itembox>;
    sequence: number;
    timestamp: number;
};