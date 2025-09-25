export type Vec2 = { x: number; y: number };

export type KartData = {
    id: number;
    playerId: number;
    position: Vec2;
    rotation: number;
};

export type ObjectsData = {
    karts?: KartData[];
};
