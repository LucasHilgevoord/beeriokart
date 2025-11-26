from dataclasses import dataclass
import math

@dataclass
class Vector2D:
    x: float = 0.0
    y: float = 0.0

    def dist(self, other: "Vector2D") -> float:
        dx = other.x - self.x
        dy = other.y - self.y
        return math.hypot(dx, dy)

@dataclass
class ProjectorResolution:
    width: int
    height: int