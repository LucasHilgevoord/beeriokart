import { Application } from 'pixi.js';

export class Game {
    public readonly app: Application;

    constructor() {
        this.app = new Application();
    }

    async init(opts: { background?: number | string; resizeTo?: Window | HTMLElement } = {}) {
        await this.app.init({
            background: opts.background ?? 0x000000,
            resizeTo: opts.resizeTo ?? window,
        });
    }

    mount(element: HTMLElement): void {
        element.appendChild(this.app.canvas);
        this.app.canvas.style.position = 'absolute';
        this.app.canvas.style.top = '0';
        this.app.canvas.style.left = '0';
    }
}
