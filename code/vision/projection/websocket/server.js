// const http = require('http');
// const { Server } = require('socket.io');

// const PORT = 8787;
// const server = http.createServer();
// const io = new Server(server, {
//   cors: { origin: '*' }
// });

// const namespace = io.of('');
// const TICK_INTERVAL = 250;

// //#region Testing
// const trackId = 1;
// let sequence = 0;
// let gameStart = false;

// const kartsSetup = [
//   { id:0, playerId:1, position: {x:800, y:860}, rotation:90, color: 0x00FF00 },
//   { id:1, playerId:2, position: {x:720, y:960}, rotation:90, color: 0xFF0000 },
//   { id:2, playerId:3, position: {x:640, y:860}, rotation:90, color: 0x0000FF },
//   { id:3, playerId:4, position: {x:560, y:960}, rotation:90, color: 0xFFFF00 },
// ];
// let karts = kartsSetup;

// const itemBoxesSetup = [
//   { id: 0, position: {x:90,  y:540}, isActive: 1 },
//   { id: 1, position: {x:230, y:540}, isActive: 1 },
// ];
// let itemBoxes = itemBoxesSetup;

// const PICKUP_DISTANCE = 20;
// //#endregion

// const now = () => Date.now();

// namespace.on('connection', (socket) => {
//   console.log('client connected:', socket.id);

//   // send socket:status wrapped as message
//   socket.emit('message', {
//     event: 'socket:status',
//     payload: { type: 'info', message: 'connected to Socket.IO', timestamp: now() },
//   });

//   gameStart = false;

//   // Per-connection: timers and a pending trigger queue
//   /** @type {Map<number, NodeJS.Timeout>} */
//   const reviveTimers = new Map();
//   /** @type {Array<any>} */
//   const pendingTriggers = [];

//   // Frontend has connected to the server, send game setup
//   const setupGame = () => {
//     karts = kartsSetup;
//     itemBoxes = itemBoxesSetup;
//     sequence = 0;

//     // Optional: clear any old timers/queued triggers when resetting
//     for (const t of reviveTimers.values()) clearTimeout(t);
//     reviveTimers.clear();
//     pendingTriggers.length = 0;

//     // send setup wrapped in message
//     socket.emit('message', {
//       event: 'game:setup',
//       payload: {
//         track: {
//           id: trackId,
//           name: 'Circuit 01',
//           svgName: 'circuit-01.svg',
//           dimensions: {
//             width: 1920,
//             heigh: 1080,
//             centerPos: { x: 1920 / 2, y: 1080 / 2 },
//           },
//           lapCount: 3,
//         },
//         objects: {
//           karts,
//           itemBoxes,
//         },
//         sequence: sequence,
//         timestamp: now(),
//       },
//     });
//   };

//   // setupGame();

//   // setupComplete → message
//   setTimeout(() => {
//     // socket.emit('message', { event: 'game:setupComplete', payload: undefined });

//     setTimeout(() => {
//       socket.emit('message', { event: 'game:start', payload: undefined });
//       gameStart = true;
//     }, 1000);
//   }, 1000);

//   // heartbeat → message
//   const hb = setInterval(() => {
//     socket.emit('message', { event: 'socket:heartbeat', payload: now() });
//   }, 1000);

//   socket.on('game:requestSetup', setupGame);
//   socket.on('socket:pong', (data) => {
//     console.log('pong', data);
//   });

//   const testLoop = setInterval(() => {
//     if (!gameStart) return;
//     const trigger = [];

//     // move karts a little
//     karts = karts.map((kart, i) => {
//       const dx = 1 * 2 + i;
//       const rotation = kart.rotation;
//       return { ...kart, position: { x: kart.position.x + dx, y: kart.position.y }, rotation };
//     });

//     // For testing, we use the 2nd kart and the 3rd item box
//     const firstKart = karts[1];
//     const targetItemBox = itemBoxes[2];

//     if (firstKart && targetItemBox) {
//       const dx = firstKart.position.x - targetItemBox.position.x;
//       const dy = firstKart.position.y - targetItemBox.position.y;
//       const distance = Math.sqrt(dx * dx + dy * dy);

//       if (distance < PICKUP_DISTANCE && targetItemBox.isActive) {
//         // Mark inactive and schedule a revive if not already scheduled
//         targetItemBox.isActive = false;

//         // Schedule revive only once per pickup
//         if (!reviveTimers.has(targetItemBox.id)) {
//           const t = setTimeout(() => {
//             console.log('revive', targetItemBox.id);
//             targetItemBox.isActive = true;

//             // Queue a trigger to be sent on the next tick
//             pendingTriggers.push({
//               name: 'reviveItemBox',
//               args: { itemBoxId: targetItemBox.id },
//               timestamp: now(),
//             });

//             reviveTimers.delete(targetItemBox.id);
//           }, 8000);

//           reviveTimers.set(targetItemBox.id, t);
//         }

//         // Add the pickup trigger for this tick
//         trigger.push({
//           name: 'itemBoxPicked',
//           args: {
//             itemBoxId: targetItemBox.id,
//             byKartId: firstKart.id,
//           },
//           timestamp: now(),
//         });
//       }
//     }

//     // Drain any pending triggers queued by timeouts into this tick's trigger set
//     if (pendingTriggers.length) {
//       trigger.push(...pendingTriggers.splice(0, pendingTriggers.length));
//     }

//     sequence += 1;

//     // send update wrapped in message
//     socket.emit('message', {
//       event: 'game:update',
//       payload: {
//         sequence: sequence,
//         timestamp: now(),
//         updates: { karts },
//       },
//     });

//     if (trigger.length) {
//       console.log('Send trigger', trigger.map(t => t.name));
//       socket.emit('message', {
//         event: 'game:trigger',
//         payload: trigger,
//       });
//     }
//   }, TICK_INTERVAL);

//   socket.on('disconnect', () => {
//     clearInterval(hb);
//     if (testLoop) clearInterval(testLoop);

//     // Clear timers & pending triggers for this connection
//     for (const t of reviveTimers.values()) clearTimeout(t);
//     reviveTimers.clear();
//     pendingTriggers.length = 0;

//     console.log('client disconnected:', socket.id);
//   });
// });

// server.listen(PORT, () => {
//   console.log(`Socket.IO listening at http://127.0.0.1:${PORT}/game`);
// });


// #region Testing sending binary data
const msgpack = require('@msgpack/msgpack');
const http = require('http');
const { Server } = require('socket.io');

const PORT = 8787; // Test server port
const httpServer = http.createServer();
const io = new Server(httpServer, {
  cors: { origin: '*' },
});

io.on('connection', (socket) => {
  console.log('Client connected:', socket.id);

  // Send binary data after connection
  setTimeout(() => {
    const karts = [
      { id: 0, position: { x: 100, y: 200 }, rotation: 90 },
      { id: 1, position: { x: 150, y: 220 }, rotation: 90 },
    ];

    const update_payload = {
      updates: { karts },
      sequence: 1,
      timestamp: Date.now(),
    };

    // Encode the object as MessagePack binary
    const binaryData = msgpack.encode(update_payload);

    socket.emit('binary', binaryData);
  }, 1000);

  socket.on('disconnect', () => {
    console.log('Client disconnected:', socket.id);
  });
});

httpServer.listen(PORT, () => {
  console.log(`Test Socket.IO server running at http://127.0.0.1:${PORT}`);
});

// #endregion