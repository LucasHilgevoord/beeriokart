import { Itembox } from "./game_objects/itembox";
import { Player } from "./game_objects/player";
import { ProjectorResolution } from "./game_objects/projector";
import { Track } from "./game_objects/track";

export type GameState = {
    projectorResolution: ProjectorResolution;
    countdownDuration: number;
    lapCount: number;
    track: Track;
    players: Record<number, Player>;
    itemboxes: Record<number, Itembox>;
    sequence: number;
    timestamp: number;
};