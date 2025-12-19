import { Container } from "pixi.js";
import { GameObject } from "../../components/gameObjects/gameObject";

export class ObjectFactory<Obj extends GameObject, D> {
    public readonly container = new Container();
    private objects = new Map<number, Obj>();

    constructor(
        private getId: (dto: D) => number,
        private create: (dto: D) => Obj,
    ) {
        this.container.sortableChildren = true;
    }

    public sync(list: D[] = []) {
        console.log("Syncing object factory with list of length", list.length);
        const objects = new Set<number>();
        for (const dto of list) objects.add(this.getId(dto));

        // remove unused/removed
        for (const id of this.objects.keys()) {
            if (!objects.has(id)) {
                console.warn("Removed object with id", id);
                this.remove(id);
            }
        }

        // add or update
        for (const dto of list) {
            const id = this.getId(dto);
            if (this.objects.has(id)) {
                this.update(dto);
            } else {
                this.add(dto);
            }
        }
    }

    public add(dto: D) {
        console.log("Adding object", dto);
        const id = this.getId(dto);

        if (this.objects.has(id))
            return this.objects.get(id)!;

        const obj = this.create(dto);
        this.objects.set(id, obj);
        this.container.addChild(obj.container);

        obj.update?.(dto as D);
        return obj;
    }

    public update(dto: D) {
        console.log("Update object", dto);
        const id = this.getId(dto);
        const obj = this.objects.get(id);
        if (!obj) {return;}

        obj.update?.(dto as D);
    }

    public get(id: number) { return this.objects.get(id); }

    public remove(id: number) {
        console.log("removing object", id);
        const obj = this.objects.get(id);
        if (!obj) return;
        obj.destroy();
        this.objects.delete(id);
        this.container.removeChild(obj.container);
    }

    public clear() {
        for (const o of this.objects.values()) o.destroy();
        this.objects.clear();
        this.container.removeChildren();
    }
}
