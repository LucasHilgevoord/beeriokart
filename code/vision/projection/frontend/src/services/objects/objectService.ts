import { Container } from "pixi.js";
import { Kart } from "../../components/gameObjects/kart";
import { ItemBox } from "../../components/gameObjects/itembox";
import { GameObjectCollection } from "./gameObjectCollection";
import { GameUpdateDTO, ItemBoxDTO, KartDTO } from "../socket/dtos";
import { GameState } from "../../core/store";

export class ObjectService {
    public readonly container = new Container();

    public kartFactory = new GameObjectCollection<Kart, KartDTO>(
        d => d.id,
        d => new Kart({ id: d.id, position: d.position, rotation: d.rotation, playerId: d.playerId, color: d.color })
    );

    public itemBoxFactory = new GameObjectCollection<ItemBox, ItemBoxDTO>(
        d => d.id,
        d => new ItemBox({ id: d.id, position: d.position })
    );

    constructor() {
        this.container.sortableChildren = true;

        // Add factories containers to main container
        this.container.addChild(this.itemBoxFactory.container);
        this.container.addChild(this.kartFactory.container);
    }

    public setupObjects(state: GameState) {
        this.kartFactory.sync(Object.values(state.karts));
        this.itemBoxFactory.sync(Object.values(state.itemBoxes));
    }

    public updateObjects(data: GameUpdateDTO) {
        if (data.updates?.karts) {
            this.kartFactory.sync(Object.values(data.updates.karts));
        }
            
        if (data.updates?.itemBoxes) {
            this.itemBoxFactory.sync(Object.values(data.updates.itemBoxes));
        }
    }

    public clear() {
        this.kartFactory.clear();
        this.itemBoxFactory.clear();
        this.container.removeChildren();
    }
}
