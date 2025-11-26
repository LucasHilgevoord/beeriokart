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
    current_placement: int = 0
    item_inventory: List[Item] | None = field(default_factory=list)