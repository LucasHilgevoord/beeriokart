export type LapCompleted = {
    name: 'lapCompleted';
    args: {
        playerId: number;
        lap: number;
    }
    timestamp?: number;
};