from dataclasses import dataclass
from models.game_objects.kart import Kart

@dataclass
class Player:
    id: int
    kart: Kart | None = None
    current_lap: int = 0
    current_node_index: int = 0