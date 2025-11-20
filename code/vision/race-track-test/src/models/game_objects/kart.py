from dataclasses import dataclass, field
from utils.types import Vector2D

@dataclass
class Kart:
    id: int
    position: Vector2D = field(default_factory=lambda: Vector2D(0, 0))
    is_out_of_bounds: bool = False
    is_force_stop: bool = False
    has_item: bool = False
    item_throw_triggered: bool = False