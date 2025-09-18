import { Game } from './game';
import { Track } from './components/track';

async function main() {
    const game = new Game();
    await game.init({
        background: 0x000000,
        resizeTo: window
    });

    const mount = document.getElementById('app') ?? document.body;
    game.mount(mount);

    const track = new Track({
        width: 600,
        height: 300,
        x: window.innerWidth / 2 - 300,
        y: window.innerHeight / 2 - 150,
        strokeWidth: 2,
        strokeColor: 0xffcc00,
        padding: 10,
    }).attachTo(game.app.stage);

    await track.setTrackSvg('/assets/track/circuit-00.svg');
}

main();
