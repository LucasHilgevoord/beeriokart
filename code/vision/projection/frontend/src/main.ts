import { Game } from './game';

async function main() {
    const game = new Game();
    const mount = document.getElementById('game') ?? document.body;
    await game.init({
        background: 0x000000,
        resizeTo: window,
    });
    game.mount(mount);
}
main();
