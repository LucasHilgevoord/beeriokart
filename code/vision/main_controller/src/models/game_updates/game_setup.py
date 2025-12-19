from dataclasses import dataclass
from typing import List
from utils.types import ProjectorResolution
from models.game_objects.itembox import Itembox
from models.game_objects.track import Track
from models.game_objects.player import Player

@dataclass
class GameSetupObjects:
    players: List[Player]
    itemboxes: List[Itembox]

@dataclass
class GameSetup:
    projector_resolution: ProjectorResolution
    countdown_duration: int
    lap_count: int
    track: Track
    objects: GameSetupObjects
    timestamp: int
