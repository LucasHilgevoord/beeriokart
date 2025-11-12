from dataclasses import dataclass
from typing import List
from models.game_objects.kart import Kart


@dataclass
class GameUpdateObjects:
    # NOTE: Atm we send the kart data only, not the player, this can be changed later if we need more info of the player to visualise
    karts: List[Kart] | None = None

@dataclass
class GameUpdate:
    updates: GameUpdateObjects | None = None
    sequence: int = 0
    timestamp: int = 0