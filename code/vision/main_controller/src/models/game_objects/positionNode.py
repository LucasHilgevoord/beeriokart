from dataclasses import dataclass, field
from utils.types import Vector2D

@dataclass
class PositionNode:
    id: int
    position: Vector2D = field(default_factory=lambda: Vector2D(0, 0))
