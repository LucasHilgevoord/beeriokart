// Note: We already got this in object/types, but it is suggested that
// it is decoupled from rendering types.
export type Vec2 = { x: number; y: number };

//#region Server Messages
//#region Game Objects
export type KartDTO = {
    id: number;
    playerId: number;
    position: Vec2;
    rotation: number;
    color: number;
};

export type ItemBoxDTO = {
    id: number;
    position: Vec2
};

export type ItemDTO = {
    id: number;
    typeId: number;
    position: Vec2
};

export type TrackDTO = {
    id: number;
    name: string;
    svgName: string;
    dimensions?: TrackDimensionDTO;
    lapCount: number;
};

export type TrackDimensionDTO = {
    width: number;
    height: number;
    centerPos: Vec2;
}
//#endregion

//#region Game Updates
export type GameSetupDTO = {
    track: TrackDTO;
    objects: {
        karts: KartDTO[];
        itemBoxes: ItemBoxDTO[];
    };
    timestamp: number;
};

export type GameUpdateDTO = {
    updates?: {
        karts?: KartDTO[];
        itemBoxes?: ItemBoxDTO[];
        items?: ItemDTO[];
    };
    sequence: number;
    timestamp: number;
};
//#endregion

//#region Game Events
export type GameTriggerDTO = ItemBoxPickedDTO | LapCompletedDTO | ReviveItemBoxDTO;
export type ItemBoxPickedDTO = {
    name: 'itemBoxPicked';
    args: {
        itemBoxId: number;
        playerId: number;
    }
    timestamp?: number;
};

export type ReviveItemBoxDTO = {
    name: 'reviveItemBox';
    args: {
        itemBoxId: number;
    }
    timestamp?: number;
}

export type LapCompletedDTO = {
    name: 'lapCompleted';
    args: {
        playerId: number;
        lap: number;
    }
    timestamp?: number;
};
//#endregion
//#endregion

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
