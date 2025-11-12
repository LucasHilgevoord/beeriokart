//#region Client Messages
export type SendPong = {
    clientTimeMs: number;
    serverTimeEchoMs?: number
}
//#endregion

//#region Socket
export type StatusMsg = {
    type: 'info' | 'warn' | 'error';
    message: string;
    timestamp: number
};
//#endregion
