import { Game } from './core/game';

(async () => {
    const game = new Game();
    await game.init({ background: 0x000000, resizeTo: window });
    game.mount(document.body);
})();
