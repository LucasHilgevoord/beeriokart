from dataclasses import dataclass
import math
from typing import Literal
import numpy as np

@dataclass
class Vector2D:
    x: float = 0
    y: float = 0

    def to_array(self) -> np.ndarray:
        return np.array([self.x, self.y])
    
    def dist(self, other: "Vector2D") -> float:
        dx = other.x - self.x
        dy = other.y - self.y
        return math.hypot(dx, dy)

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
    
@dataclass
class StatusMsg:
    type: Literal["info", "warn", "error"]
    message: str
    timestamp: int
    
@dataclass
class CanBusSendMessage:
    player_id: int
    force_stop: bool
    boost_active: bool
    
@dataclass
class CanBusRecvMessage:
    player_id: int
    item_btn: bool

@dataclass 
class ColorRange:
    player_id: int
    color: str
    lower: list[int]
    upper: list[int]