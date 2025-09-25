import { Container } from "pixi.js";
import type { GameObject } from "../objects/gameObject";
import type { ObjectsData, KartData, ItemBoxData } from "../objects/types";
import { Kart } from "../objects/kart";
import { ItemBox } from "../objects/itembox";

export class ObjectManager {
    public readonly container = new Container();
    private objects = new Map<number, GameObject>();

    constructor() {
        this.container.sortableChildren = true;
    }

    public clear() {
        for (const obj of this.objects.values()) {
            obj.destroy();
        }
        this.objects.clear();
        this.container.removeChildren();
    }

    public addKart(d: KartData) { return this.add(new Kart(d)); }
    public addItemBox(d: ItemBoxData) { return this.add(new ItemBox(d)); }

    public remove(id: number) {
        const obj = this.objects.get(id);
        if (!obj) return;
        obj.destroy();
        this.objects.delete(id);
    }

    public get(id: number) { return this.objects.get(id); }

    private add(obj: GameObject) {
        this.objects.set(obj.id, obj);
        this.container.addChild(obj.container);
        return obj;
    }

    public update(dt: number) {
        for (const o of this.objects.values()) o.update(dt);
    }

    public loadFromData(data: ObjectsData) {
        this.clear();
        data.karts?.forEach(k => this.addKart(k));
        data.itemBoxes?.forEach(k => this.addItemBox(k));
    }
}
