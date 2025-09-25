import { Container } from 'pixi.js';
import { GameLayer } from './gameLayer';
import { CircuitLayer } from './circuitLayer';

export class LayerManager {
    public readonly root = new Container();
    public readonly game = new GameLayer();
    public readonly circuit = new CircuitLayer();

    mount(stage: Container, gameW: number, gameH: number) {
        stage.addChild(this.game.container);
        stage.addChild(this.circuit.container);
        this.resize(gameW, gameH);
    }

    resize(gameW: number, gameH: number) {
        this.game.container.position.set(0, 0);
        this.game.setSize(gameW, gameH);
    }
}