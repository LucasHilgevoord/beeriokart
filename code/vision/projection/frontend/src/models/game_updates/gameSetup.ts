import { Itembox } from "../game_objects/itembox";
import { Kart } from "../game_objects/kart";
import { ProjectorResolution } from "../game_objects/projector";
import { Track } from "../game_objects/track";

export type GameSetup = {
    projectorResolution: ProjectorResolution;
    track: Track;
    objects: {
        karts: Kart[];
        itemboxes: Itembox[];
    };
    timestamp: number;
};