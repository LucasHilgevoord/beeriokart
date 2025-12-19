import { Item } from "../game_objects/item";
import { Itembox } from "../game_objects/itembox";
import { Player } from "../game_objects/player";

export type GameUpdate = {
    updates?: {
        players: Player[];
        itemboxes?: Itembox[];
        items?: Item[];
    };
    sequence: number;
    timestamp: number;
};