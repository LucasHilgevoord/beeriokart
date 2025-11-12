import { Container } from "pixi.js";
import { Kart } from "../../components/gameObjects/kart";
import { Kart as KartData} from "../../models/game_objects/kart";
import { Itembox } from "../../components/gameObjects/itembox";
import { Itembox as ItemboxData} from "../../models/game_objects/itembox";
import { GameObjectCollection } from "./gameObjectCollection";
import { GameState } from "../../models/gameState";
import { GameUpdate } from "../../models/game_updates/gameUpdate";

export class ObjectService {
    public readonly container = new Container();

    public kartFactory = new GameObjectCollection<Kart, KartData>(
        d => d.id,
        d => new Kart({ id: d.id, position: d.position, isOutOfBounds: d.isOutOfBounds})
    );

    public itemboxFactory = new GameObjectCollection<Itembox, ItemboxData>(
        d => d.id,
        d => new Itembox({ id: d.id, position: d.position, isActive: d.isActive})
    );

    constructor() {
        this.container.sortableChildren = true;

        // Add factories containers to main container
        this.container.addChild(this.itemboxFactory.container);
        this.container.addChild(this.kartFactory.container);
    }

    public setupObjects(state: GameState) {
        this.kartFactory.sync(Object.values(state.karts));
        this.itemboxFactory.sync(Object.values(state.itemboxes));
    }

    public updateObjects(data: GameUpdate) {
        if (data.updates?.karts) {
            this.kartFactory.sync(Object.values(data.updates.karts));
        }
            
        if (data.updates?.itemboxes) {
            this.itemboxFactory.sync(Object.values(data.updates.itemboxes));
        }
    }

    public clear() {
        this.kartFactory.clear();
        this.itemboxFactory.clear();
        this.container.removeChildren();
    }
}
