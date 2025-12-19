from dataclasses import dataclass
from utils.types import Vector2D

@dataclass
class Checkpoint:
    id: int
    position: Vector2D | None = None
    line_start: Vector2D | None = None
    line_end: Vector2D | None = None
    width: float = 170.0
