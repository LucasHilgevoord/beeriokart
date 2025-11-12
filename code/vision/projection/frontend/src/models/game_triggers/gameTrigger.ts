import { ItemboxCollected } from "./itemboxCollected";
import { LapCompleted } from "./lapCompleted";
import { ReviveItembox } from "./reviveItembox";

export type GameTrigger = ItemboxCollected | LapCompleted | ReviveItembox;