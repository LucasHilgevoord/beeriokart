import { io, Socket } from 'socket.io-client';
import { type ServerEvents, type ClientEvents, ServerEvent } from './events';
import { onGameTrigger, onGameSetup, onGameUpdate, onSocketHeartbeat, onSocketStatus, onSetupComplate, onGameStart } from './handlers';

let socket: Socket<ServerEvents, ClientEvents> | null = null;
const SOCKET_URL = 'http://127.0.0.1:8787';

export function getSocket() {
    if (!socket) {
        socket = io(`${SOCKET_URL}/game`, {
            transports: ['websocket'],
            autoConnect: false,
            reconnection: true,
            reconnectionAttempts: Infinity,
            reconnectionDelay: 500,
            reconnectionDelayMax: 5000,
            timeout: 10000,
        });

        socket.on('connect', () => console.log('connected', socket!.id));
        socket.on('disconnect', (r) => console.log('disconnected', r));
        socket.on('connect_error', (e) => console.warn('connect_error', e));
        socket.io.on('reconnect', (n) => console.log('reconnected', n));
    }
    return socket!;
}

export function startClient() {
    const socket = getSocket();

    socket.on(ServerEvent.gameSetup, onGameSetup);
    socket.on(ServerEvent.gameSetupComplete, onSetupComplate);
    socket.on(ServerEvent.gameStart, onGameStart);
    socket.on(ServerEvent.gameUpdate, onGameUpdate);
    socket.on(ServerEvent.gameTrigger, onGameTrigger);
    socket.on(ServerEvent.socketStatus, onSocketStatus);
    socket.on(ServerEvent.socketHeartbeat, onSocketHeartbeat);
    socket.connect();

    socket.io.on('reconnect', () => {
        console.log('reconnected');
    });

    return () => {
        socket.off(ServerEvent.gameSetup, onGameSetup);
        socket.off(ServerEvent.gameSetupComplete, onSetupComplate);
        socket.off(ServerEvent.gameStart, onGameStart);
        socket.off(ServerEvent.gameUpdate, onGameUpdate);
        socket.off(ServerEvent.gameTrigger, onGameTrigger);
        socket.off(ServerEvent.socketStatus, onSocketStatus);
        socket.off(ServerEvent.socketHeartbeat, onSocketHeartbeat);
        socket.disconnect();
    };
}