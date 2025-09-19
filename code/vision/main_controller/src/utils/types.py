from dataclasses import dataclass

@dataclass
class Vector2D:
    x: float
    y: float

@dataclass
class TrackedKart:
    id: int
    position: Vector2D
