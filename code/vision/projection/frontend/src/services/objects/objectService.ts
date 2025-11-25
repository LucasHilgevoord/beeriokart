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

    public playerCardFactory = new GameObjectCollection<PlayerCard, PlayerData>(
        d => d.id,
        d => new PlayerCard(d, this.playerCardPositions[d.id - 1], this.lapCount)
    );

    private playerCardPositions: Vec2[] = [];
    private lapCount: number = 3;

    constructor() {
        this.container.sortableChildren = true;

        // Add factories containers to main container
        this.container.addChild(this.itemboxFactory.container);
        this.container.addChild(this.kartFactory.container);
        this.container.addChild(this.playerCardFactory.container);
    }

    public setupObjects(state: GameState) {
        this.playerCardPositions = state.track.playerCardPositions
            ? Object.values(state.track.playerCardPositions)
            : [];
        this.lapCount = state.lapCount || 3;

        this.clear();
        this.kartFactory.sync(this.mapPlayersToKarts(state.players));
        this.itemboxFactory.sync(Object.values(state.itemboxes));
        this.playerCardFactory.sync(Object.values(state.players));
    }

    public updateObjects(data: GameUpdate) {
        if (data.updates?.players) {
            this.kartFactory.sync(this.mapPlayersToKarts(data.updates.players));
            this.playerCardFactory.sync(data.updates.players);
        }
            
        if (data.updates?.itemboxes) {
            this.itemboxFactory.sync(Object.values(data.updates.itemboxes));
        }
    }

    private mapPlayersToKarts(players: Record<number, Player> | Player[]) {
        const list = Array.isArray(players)
            ? players
            : Object.values(players);

        return list.map(p => ({
            id: p.id,
            position: p.kart.position,
            isOutOfBounds: p.kart.isOutOfBounds
        }));
    }

    public clear() {
        this.playerCardFactory.clear();
        this.kartFactory.clear();
        this.itemboxFactory.clear();
        // this.container.removeChildren(); // Breaks Debug Mode
    }
}
