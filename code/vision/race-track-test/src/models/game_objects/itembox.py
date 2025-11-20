from dataclasses import dataclass
from utils.types import Vector2D

@dataclass
class Itembox:
    id: int
    position: Vector2D | None = None
    is_active: bool = True
