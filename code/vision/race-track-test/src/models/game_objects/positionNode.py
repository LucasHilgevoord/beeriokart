from dataclasses import dataclass
from utils.types import Vector2D

@dataclass
class PositionNode:
    id: int
    position: Vector2D | None = None
