from dataclasses import dataclass, field
from typing import List
from utils.types import Vector2D
from models.game_objects.item import Item
from models.game_objects.kart import Kart

@dataclass
class Player:
    id: int
    kart: Kart | None = None
    current_lap: int = 1
    current_checkpoint_index: int = 0
    current_placement: int | None = None
    item_inventory: List[Item] = field(default_factory=list)
    item_button_pressed: bool = False

    is_finished: bool = False

    def to_dto(self, current_checkpoint_pos: Vector2D = None) -> "PlayerDTO":
        return PlayerDTO(
            id=self.id,
            kart=self.kart.to_dto(current_checkpoint_pos),
            current_lap=self.current_lap,
            current_placement=self.current_placement if self.current_placement is not None else -1,
            item_inventory=[item.type_id for item in self.item_inventory] if self.item_inventory else [],
        )
    
    def reset(self):
        self.current_lap = 1
        self.current_checkpoint_index = 0
        self.current_placement = None
        self.item_inventory.clear()
        self.item_button_pressed = False
        self.is_finished = False
        if self.kart:
            self.kart.reset()

@dataclass
class PlayerDTO:
    id: int
    kart: Kart | None
    current_lap: int
    current_placement: int
    item_inventory: List[int]
