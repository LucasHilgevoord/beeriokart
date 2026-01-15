# Game Rendering

Rendering in the frontend is handled using **PIXI.js**. The rendering system is designed to be data driven, where visual elements directly reflect the current game state received from the backend.

The rendering pipeline is structured around **layers**, allowing different visual elements to be separated, ordered, and managed independently.

## PIXI.js
PIXI.js is used to render all visual elements such as the track, karts, itemboxes, items, and UI overlays.
A single PIXI application is created and attached to the DOM:

```ts
this.app = new Application({
  width: resolution.width,
  height: resolution.height,
  backgroundAlpha: 0,
  antialias: true,
});
```

All game objects render into Pixi `Container` instances, which are then added to the main stage. This allows objects to be grouped, updated, and removed efficiently.
Rendering updates are driven by backend updates rather than having frontend logic. When new game data arrives, the corresponding objects are updated or re-rendered.

## Layers
To keep rendering structured, the scene is divided into multiple layers. Each layer is responsible for rendering a specific part of the game and extends a shared base layer class.

### Base Layer
The `BaseLayer` provides a common interface for all layers and owns a Pixi container:

```ts
export abstract class BaseLayer {
  public readonly container = new Container();
  abstract onResize(resolution: Resolution): void;
}
```
This ensures all layers support resizing.

### Circuit Layer
The `CircuitLayer` is responsible for rendering the static track visuals. It loads and displays the SVG track and does not change during gameplay.

Because the circuit does not update frequently, it is rendered once during setup.

### Game Layer
The `GameLayer` renders all dynamic objects such as karts, items, itemboxes, and player UI elements. It contains the `ObjectService`, which manages the lifecycle of game objects.

During gameplay, this layer is updated whenever new game updates are received from the backend.

## Layer Management and Ordering
Layers are added to the stage in a fixed order to control draw priority:

```ts
this.stage.addChild(this.circuitLayer.container);
this.stage.addChild(this.gameLayer.container);
```
Within each layer, `sortableChildren` is enabled where needed to ensure correct depth ordering between objects.

## Layout and Resizing
The `LayoutManager` is responsible for handling resolution changes and scaling. When the projector resolution changes, all layers are notified so they can update their layout:
```ts
this.layers.forEach(layer => layer.onResize(this.resolution));
```

## Rendering Flow

1. PIXI application is initialized with the active resolution
2. Layers are created and added to the stage
3. Static elements (track) are rendered once
4. Dynamic objects are created and updated based on backend messages
5. Layout manager updates layers on resolution changes
