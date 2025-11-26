import math
from utils.types import ProjectorResolution, Vector2D

def is_left_of_line(a: Vector2D, b: Vector2D, c: Vector2D) -> bool:
    """
    Returns True if points (a, b, c) make a counter-clockwise turn.
    This means C lies to the left of the line AB.
    """
    return (c.y - a.y) * (b.x - a.x) > (b.y - a.y) * (c.x - a.x)


def do_segments_intersect(a1: Vector2D, a2: Vector2D, b1: Vector2D, b2: Vector2D) -> bool:
    """
    Two segments intersect if:
      - p1 and p2 lie on opposite sides of line q1q2
      - q1 and q2 lie on opposite sides of line p1p2
    """
    return (is_left_of_line(a1, b1, b2) != is_left_of_line(a2, b1, b2)) and (is_left_of_line(a1, a2, b1) != is_left_of_line(a1, a2, b2))

def angle_between(v1: Vector2D, v2: Vector2D) -> float:
    """Return angle between v1 and v2 in radians."""
    dot = v1.x * v2.x + v1.y * v2.y
    mag1 = math.hypot(v1.x, v1.y)
    mag2 = math.hypot(v2.x, v2.y)
    if mag1 == 0 or mag2 == 0:
        return 0.0

    # Clamp value to avoid numerical issues
    cos_theta = max(-1.0, min(1.0, dot / (mag1 * mag2)))
    return math.acos(cos_theta)

def collides(pos: Vector2D, center: Vector2D, radius: float) -> bool:
    dx = pos.x - center.x
    dy = pos.y - center.y
    return dx * dx + dy * dy <= radius * radius

def unnormalize_position(position: Vector2D, resolution: ProjectorResolution) -> Vector2D:
    width, height = resolution.width, resolution.height
    return Vector2D(int(position.x * width), int(position.y * height))