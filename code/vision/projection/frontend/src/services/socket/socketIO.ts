import { io, Socket } from 'socket.io-client';
import { type ServerEvents, type ClientEvents, ClientEvent } from './events';
import {onServerMessage } from './handlers';
import { decode } from '@msgpack/msgpack';

let socket: Socket<ServerEvents, ClientEvents> | null = null;
//const SOCKET_URL = 'http://127.0.0.1:8787'; // PC
const SOCKET_URL = 'http://localhost:5000'; // RASPI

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
            let connectName = {name: "Frontend"};
            socket?.emit(ClientEvent.register, connectName);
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
    socket.on("binary", (data: ArrayBuffer) => {
        const payload : any = decode(new Uint8Array(data));
        console.log(payload.updates.karts);
    });

    socket.on("message", onServerMessage);
    socket.connect();

    socket.io.on('reconnect', () => {
        console.log('reconnected');
    });

    return () => {
        socket.off("message", onServerMessage);
        socket.disconnect();
    };
}