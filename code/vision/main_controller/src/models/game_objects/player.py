from dataclasses import dataclass, field
from typing import List
from models.game_objects.item import Item
from models.game_objects.kart import Kart

@dataclass
class Player:
    id: int
    kart: Kart | None = None
    current_lap: int = 0
    current_checkpoint_index: int = 0
    current_placement: int | None = None
    item_inventory: List[Item] = field(default_factory=list)

    def to_dto(self) -> "PlayerDTO":
        return PlayerDTO(
            id=self.id,
            kart=self.kart,
            current_lap=self.current_lap,
            current_placement=self.current_placement if self.current_placement is not None else -1,
            item_inventory=[item.type_id for item in self.item_inventory] if self.item_inventory else [],
        )

@dataclass
class PlayerDTO:
    id: int
    kart: Kart | None
    current_lap: int
    current_placement: int
    item_inventory: List[int]
