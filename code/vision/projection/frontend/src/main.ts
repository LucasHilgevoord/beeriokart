import { Game } from './core/game';
import { startClient } from './services/socket/socketIO';

(async () => {
    // TODO: Show splashscreen
    // await Start Socket Client

    // Start the game
    const game = new Game();
    await game.init();
    game.mount(document.body);

    startClient();
})();
