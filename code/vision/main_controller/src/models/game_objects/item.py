from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from utils.types import Vector2D


# Enum for item types
class ItemType(Enum):
    RED_MUSHROOM = 0
    BANANA = 1
    GREEN_SHELL = 2
    COIN = 5
    BOOMERANG = 6
    RED_SHELL = 7


@dataclass
class Item():
    id: int
    type_id: int
    name: str
    alive_time_in_ms: int = 0
    duration_in_ms: int | None = None # Duration the item effect lasts when activated
    stun_duration_in_ms: int | None = None # Duration the item stuns a player when hit
    position: Vector2D | None = None
    collision_radius: float | None = None
    caster_id: int | None = None  # Player who used/threw the item

    def to_dto(self) -> ItemDTO:
        return ItemDTO(
            id=self.id,
            position=self.position,
            caster_id=self.caster_id,
            type_id=self.type_id
        )

@dataclass
class ItemDTO():
    id: int
    type_id: int
    position: Vector2D
    caster_id: int