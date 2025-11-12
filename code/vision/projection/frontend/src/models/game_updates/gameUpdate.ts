import { Item } from "../game_objects/item";
import { Itembox } from "../game_objects/itembox";
import { Kart } from "../game_objects/kart";

export type GameUpdate = {
    updates?: {
        karts?: Kart[];
        itemboxes?: Itembox[];
        items?: Item[];
    };
    sequence: number;
    timestamp: number;
};