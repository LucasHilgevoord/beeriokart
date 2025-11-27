import { Game } from './core/game';
import { startClient } from './services/socket/socketIO';

(async () => {
    // Start the game
    const game = new Game();
    await game.init();
    game.mount(document.body);

    startClient();
})();
