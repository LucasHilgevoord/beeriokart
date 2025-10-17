from dataclasses import dataclass
from typing import List, Literal, Optional
import numpy as np

@dataclass
class Vector2D:
    x: float
    y: float

    def to_array(self) -> np.ndarray:
        return np.array([self.x, self.y])


@dataclass
class Corner:
    id: int
    position: Vector2D


@dataclass
class TrackedKart:
    id: int
    position: Vector2D


@dataclass
class ServerMessage:
    event: str
    payload: any

#Region: Projection
# Game Objects
@dataclass
class Kart:
    id: int
    playerId: int
    position: Vector2D
    rotation: int
    color: int


@dataclass
class ItemBox:
    id: int
    position: Vector2D
    isActive: bool


@dataclass
class TrackDimensions:
    width: int
    height: int
    centerPos: Vector2D


@dataclass
class Track:
    id: int
    dimensions: TrackDimensions
    lapCount: int


# Game Updates
@dataclass
class GameSetupObjects:
    karts: List[Kart]
    itemBoxes: List[ItemBox]


@dataclass
class GameSetup:
    track: Track
    objects: GameSetupObjects
    sequence: int
    timestamp: int

@dataclass
class GameUpdateObjects:
    karts: Optional[List[Kart]] = None
    itemBoxes: Optional[List[ItemBox]] = None


@dataclass
class GameUpdate:
    updates: Optional[GameUpdateObjects] = None
    sequence: int = 0

    timestamp: int = 0

#Game Triggers
@dataclass
class ItemBoxPickedDTO:
    name: str = "itemBoxPicked"
    itemBoxId: int = 0
    playerId: int = 0
    timestamp: Optional[int] = None


@dataclass
class ReviveItemBoxDTO:
    name: str = "reviveItemBox"
    itemBoxId: int = 0
    timestamp: Optional[int] = None


@dataclass
class LapCompletedDTO:
    name: str = "lapCompleted"
    playerId: int = 0
    lap: int = 0
    timestamp: Optional[int] = None

@dataclass
class StatusMsg:
    type: Literal["info", "warn", "error"]
    message: str
    timestamp: int
@dataclass
class CanBusSendMessage:
    playerid: int
    forceStop: bool
    boostActive: bool
    
@dataclass
class CanBusRecvMessage:
    playerid: int
    itembtn: bool
