# GameObjects

The frontend renders *game objects* based on data coming from the backend. The goal is to keep rendering to match as closely with the backend: objects get **created**, **updated**, or **removed** depending on the newest game state / update payload.

Most objects follow the same pattern:

- A `GameObject` base class owns a Pixi `Container`
- Objects (Kart / Itembox / Item) implement `update(dto)` to update
- A collection keeps track of instances by `id` and syncs them with incoming DTOs
- An `ObjectService` groups all collections and applies backend updates in one place

## GameObjectCollection

`GameObjectCollection` is a generic container that manages a group of objects of the same type (karts, itemboxes, items, player cards). It keeps a `Map<number, Obj>` internally and has a `sync()` method.

What `sync()` does:

1. Creates a set of IDs from the incoming DTO list
2. Removes objects that no longer exist in the list
3. Adds new objects
4. Updates existing objects

Because this is generic, it can be reused for every object type.

The key parts are:

```ts
constructor(
  private getId: (dto: D) => number,
  private create: (dto: D) => Obj,
) {
  this.container.sortableChildren = true;
}
```

And object creation:

```ts
public add(dto: D) {
  const id = this.getId(dto);

  if (this.objects.has(id))
    return this.objects.get(id)!;

  const obj = this.create(dto);
  this.objects.set(id, obj);
  this.container.addChild(obj.container);

  obj.update?.(dto as D);
  return obj;
}
```

Game objects extend `GameObject`, which provides the Pixi container and shared helpers:

```ts
export abstract class GameObject {
  public readonly container = new Container();
  constructor(public readonly id: number) {}

  public setPosition(p: Vec2) {
    this.container.position.set(p.x, p.y);
  }

  public destroy() {
    this.container.destroy({ children: true });
  }

  public update(data: any): void {};
}
```

## Object Service

`ObjectService` is the place that owns the different object collections and applies backend state updates to them. This prevents random parts of the frontend from having to manage object lifetimes.

It sets up collections like this:

```ts
public kartFactory = new GameObjectCollection<Kart, KartData>(
  d => d.id,
  d => new Kart({ id: d.id, position: d.position, isOutOfBounds: d.isOutOfBounds, currentCheckpointPos: d.currentCheckpointPos })
);
```

### Setup phase
When the backend sends the initial setup state, objects are created and containers are layered in a fixed order:

```ts
this.container.addChild(this.itemboxFactory.container);
this.container.addChild(this.kartFactory.container);
this.container.addChild(this.playerCardFactory.container);
this.container.addChild(this.itemFactory.container);

this.kartFactory.sync(this.mapPlayersToKarts(state.players));
this.itemboxFactory.sync(Object.values(state.itemboxes));
this.playerCardFactory.sync(Object.values(state.players));
this.itemFactory.sync(Object.values(state.items));
```

### Update phase
During the race, the backend sends `GameUpdate` messages. The service only syncs collections that are present in the update payload:

```ts
public updateObjects(data: GameUpdate) {
  if (data.updates?.players) {
    this.kartFactory.sync(this.mapPlayersToKarts(data.updates.players));
    this.playerCardFactory.sync(data.updates.players);
  }

  if (data.updates?.itemboxes)
    this.itemboxFactory.sync(Object.values(data.updates.itemboxes));

  if (data.updates?.items)
    this.itemFactory.sync(Object.values(data.updates.items));
}
```

### Example: how an object updates
A `Kart` is drawn with Pixi `Graphics` and updated every tick:

```ts
public update(data: KartData) {
  this.setPosition(data.position);
  this.drawKart(data);
  this.drawRecoveryLine(data.isOutOfBounds, data.currentCheckpointPos);
}
```

An `Itembox` is an `AnimatedSprite` and simply toggles visibility based on backend state:
```ts
public update(data: ItemboxData) {
  this.setPosition(data.position);
  this.setVisibility(data.isActive);
}
```

The objects only update when there is an update for that item in the backend payload.