from dataclasses import dataclass
from typing import List
from game_objects.itembox import Itembox
from game_objects.player import Player

@dataclass
class GameUpdateObjects:
    players: List[Player] | None = None
    itemboxes: List[Itembox] | None = None

@dataclass
class GameUpdate:
    updates: GameUpdateObjects | None = None
    sequence: int = 0
    timestamp: int = 0