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

    def lerp(self, other: "Vector2D", t: float) -> "Vector2D":
        return Vector2D(
            self.x + (other.x - self.x) * t,
            self.y + (other.y - self.y) * t,
        )

    def copy(self) -> "Vector2D":
        return Vector2D(self.x, self.y)
@dataclass
class ProjectorResolution:
    width: int
    height: int
    center_pos: Vector2D