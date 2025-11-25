import { Item } from "./item";
import { Kart } from "./kart";

export type Player = {
    id: number;
    kart: Kart;
    currentLap: number;
    currentCheckpointIndex: number;
    currentPlacement: number;
    itemInventory: number[];
};