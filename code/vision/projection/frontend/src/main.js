import {Application} from "pixi.js";

(async () => {
    const app = new Application();

    await app.init({
        width: window.innerWidth,
        height: window.innerHeight,
        backgroundColor: 0x000000,
        // antialias: true
    });

    app.canvas.style.position = 'absolute';

    document.body.appendChild(app.canvas);
})();