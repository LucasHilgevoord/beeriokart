from dataclasses import dataclass

@dataclass
class Vector2D:
    x: float
    y: float

@dataclass
class Corner:
    id: int
    position: Vector2D


@dataclass
class TrackedKart:
    id: int
    position: Vector2D
