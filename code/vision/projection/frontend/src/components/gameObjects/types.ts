export type Vec2 = { x: number; y: number };

export type KartData = {
    id: number;
    playerId: number;
    position: Vec2;
    rotation: number;
    color: number;
    isOutOfBounds: boolean;
};

export type ItemBoxData = {
    id: number;
    position: Vec2;
}

export type ObjectsData = {
    karts?: KartData[];
    itemBoxes?: ItemBoxData[];
};
