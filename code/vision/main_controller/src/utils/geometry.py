# utils/geometry.py
import math
from utils.types import ProjectorResolution, Vector2D

# Small tolerance to handle floating point jitter
EPS = 1e-9


def _orient(a: Vector2D, b: Vector2D, c: Vector2D) -> float:
    # Returns the orientation of the triplet (a, b, c)
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)


def _on_segment(a: Vector2D, b: Vector2D, p: Vector2D) -> bool:
    # Checks whether p lies within the bounding of the segment a-b.
    return (
        min(a.x, b.x) - EPS <= p.x <= max(a.x, b.x) + EPS
        and min(a.y, b.y) - EPS <= p.y <= max(a.y, b.y) + EPS
    )


def do_segments_intersect(a1: Vector2D, a2: Vector2D, b1: Vector2D, b2: Vector2D) -> bool:
    o1 = _orient(a1, a2, b1)
    o2 = _orient(a1, a2, b2)
    o3 = _orient(b1, b2, a1)
    o4 = _orient(b1, b2, a2)

    # Checks if the segments are on opposite sides
    a_straddles = (o1 > EPS and o2 < -EPS) or (o1 < -EPS and o2 > EPS)
    b_straddles = (o3 > EPS and o4 < -EPS) or (o3 < -EPS and o4 > EPS)
    if a_straddles and b_straddles:
        return True

    # Extra checks for collinear/overlapping cases
    if abs(o1) <= EPS and _on_segment(a1, a2, b1):
        return True
    if abs(o2) <= EPS and _on_segment(a1, a2, b2):
        return True
    if abs(o3) <= EPS and _on_segment(b1, b2, a1):
        return True
    if abs(o4) <= EPS and _on_segment(b1, b2, a2):
        return True

    return False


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
