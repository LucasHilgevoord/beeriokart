import { Container } from "pixi.js";
import { Kart } from "../../components/gameObjects/kart";
import { Kart as KartData} from "../../models/game_objects/kart";
import { Itembox } from "../../components/gameObjects/itembox";
import { Itembox as ItemboxData} from "../../models/game_objects/itembox";
import { GameObjectCollection } from "./gameObjectCollection";
import { GameState } from "../../models/gameState";
import { GameUpdate } from "../../models/game_updates/gameUpdate";
import { PlayerCard } from "../../components/gameObjects/playerCard";
import { Player, Player as PlayerData } from "../../models/game_objects/player";
import { Vec2 } from "../../models/utils";
import { Item } from "../../components/gameObjects/item";
import { Item as ItemData } from "../../models/game_objects/item";

export class ObjectService {
    public readonly container = new Container();

    public kartFactory = new GameObjectCollection<Kart, KartData>(
        d => d.id,
        d => new Kart({ id: d.id, position: d.position, isOutOfBounds: d.isOutOfBounds, currentCheckpointPos: d.currentCheckpointPos})
    );

    public itemboxFactory = new GameObjectCollection<Itembox, ItemboxData>(
        d => d.id,
        d => new Itembox({ id: d.id, position: d.position, isActive: d.isActive})
    );

    public playerCardFactory = new GameObjectCollection<PlayerCard, PlayerData>(
        d => d.id,
        d => new PlayerCard(d, this.playerCardPositions[d.id], this.lapCount)
    );

    public itemFactory = new GameObjectCollection<Item, ItemData>(
        d => d.id, 
        d => new Item(d)
    );

    private playerCardPositions: Vec2[] = [];
    private lapCount: number = 3;

    constructor() {
        this.container.sortableChildren = true;
    }

    public setupObjects(state: GameState) {
        console.log('Setting up objects in objectService: ', state)

        this.playerCardPositions = state.track.playerCardPositions
            ? Object.values(state.track.playerCardPositions)
            : [];
        this.lapCount = state.lapCount;
        this.clear();
        this.container.addChild(this.itemboxFactory.container);
        this.container.addChild(this.kartFactory.container);
        this.container.addChild(this.playerCardFactory.container);
        this.container.addChild(this.itemFactory.container);

        this.kartFactory.sync(this.mapPlayersToKarts(state.players));
        this.itemboxFactory.sync(Object.values(state.itemboxes));
        this.playerCardFactory.sync(Object.values(state.players));
        this.itemFactory.sync(Object.values(state.items));
    }

    public updateObjects(data: GameUpdate) {
        console.log("ObjectService: updateObjects");
        if (data.updates?.players) {
            this.kartFactory.sync(this.mapPlayersToKarts(data.updates.players));
            this.playerCardFactory.sync(data.updates.players);
        }
            
        if (data.updates?.itemboxes)
            this.itemboxFactory.sync(Object.values(data.updates.itemboxes));
        
        if (data.updates?.items)
            this.itemFactory.sync(Object.values(data.updates.items))
    }

    private mapPlayersToKarts(players: Record<number, Player> | Player[]) {
        const list = Array.isArray(players)
            ? players
            : Object.values(players);

        return list.map(p => ({
            id: p.id,
            position: p.kart.position,
            isOutOfBounds: p.kart.isOutOfBounds,
            currentCheckpointPos: p.kart.currentCheckpointPos
        }));
    }

    public clear() {
        this.clearEntities();
        this.container.removeChildren(); // Breaks Debug Mode
    }
    
    public clearEntities() {
        this.playerCardFactory.clear();
        this.kartFactory.clear();
        this.itemboxFactory.clear();
        this.itemFactory.clear();
    }
}
