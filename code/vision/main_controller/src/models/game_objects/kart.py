from dataclasses import dataclass, field
from utils.types import Vector2D

@dataclass
class Kart:
    id: int
    position: Vector2D = field(default_factory=lambda: Vector2D(0, 0))
    is_out_of_bounds: bool = False
    previous_out_of_bounds: bool = False
    current_checkpoint_pos: Vector2D | None = None

    is_force_stop: bool = False
    is_boosting: bool = False
    is_slowed: bool = False
    stun_countdown_in_ms: int = 0

    # These attributes are for in the physical kart, but are used for simulation
    max_speed: float = 400
    boost_speed: float = 400
    normal_speed: float = 300
    steer_angle_deg: float = 10

    
    def to_dto(self, current_checkpoint_pos: Vector2D = None) -> "KartDTO":
        return KartDTO(
            id=self.id,
            position=self.position,
            is_out_of_bounds=self.is_out_of_bounds,
            current_checkpoint_pos=current_checkpoint_pos if current_checkpoint_pos is not None else None,
        )


@dataclass
class KartDTO:
    id: int
    position: Vector2D = field(default_factory=lambda: Vector2D(0, 0))
    is_out_of_bounds: bool = False
    current_checkpoint_pos: Vector2D | None = None