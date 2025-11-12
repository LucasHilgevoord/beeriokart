from dataclasses import dataclass
from typing import Literal
import numpy as np

@dataclass
class Vector2D:
    x: float = 0
    y: float = 0

    def to_array(self) -> np.ndarray:
        return np.array([self.x, self.y])

@dataclass
class Corner:
    id: int
    position: Vector2D


@dataclass
class ServerMessage:
    event: str
    payload: any


#Region: Projection
@dataclass
class ProjectorResolution:
    width: int
    height: int
    center_pos: Vector2D
    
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
