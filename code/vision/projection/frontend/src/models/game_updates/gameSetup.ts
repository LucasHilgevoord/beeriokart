import { Itembox } from "../game_objects/itembox";
import { Player } from "../game_objects/player";
import { ProjectorResolution } from "../game_objects/projector";
import { Track } from "../game_objects/track";
import { Vec2 } from "../utils";

export type GameSetup = {
    projectorResolution: ProjectorResolution;
    lapCount: number;
    countdownDuration: number;
    playerStartPositions: Vec2[];
    max_checkpoint_skip: number;
    track: Track;
    objects: {
        players: Player[];
        itemboxes: Itembox[];
    };
    timestamp: number;
};