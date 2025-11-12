import humps from "humps";
import { io, Socket } from 'socket.io-client';
import { type ServerEvents, type ClientEvents, ClientEvent } from './events';
import { onServerMessage } from './handlers';

let socket: Socket<ServerEvents, ClientEvents> | null = null;
const SOCKET_URL = 'http://localhost:5000';

export function getSocket() {
    if (!socket) {
        socket = io(`${SOCKET_URL}`, {
            transports: ['websocket'],
            autoConnect: false,
            reconnection: true,
            reconnectionAttempts: Infinity,
            reconnectionDelay: 500,
            reconnectionDelayMax: 5000,
            timeout: 10000,
        });

        socket.on('connect', () => {
            socket?.emit(ClientEvent.register, { name: "Frontend" });
            console.log('connected', socket!.id);
        });
        socket.on('disconnect', (r) => console.log('disconnected', r));
        socket.on('connect_error', (e) => console.warn('connect_error', e));
        socket.io.on('reconnect', (n) => console.log('reconnected', n));
    }
    return socket!;
}

export function startClient() {
    const socket = getSocket();

    socket.on("message", (raw: any) => {
        const normalized = {
            event: raw?.event,
            payload: humps.camelizeKeys(raw?.payload),
        } as Parameters<typeof onServerMessage>[0];

        onServerMessage(normalized);
    });

    socket.connect();

    socket.io.on('reconnect', () => {
        console.log('reconnected');
    });

    return () => {
        socket.off("message", onServerMessage);
        socket.disconnect();
    };
}
