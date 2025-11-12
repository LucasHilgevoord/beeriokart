from dataclasses import dataclass
from typing import List

from utils.types import ProjectorResolution
from models.game_objects.itembox import Itembox
from models.game_objects.track import Track
from models.game_objects.kart import Kart

@dataclass
class GameSetupObjects:
    karts: List[Kart]
    itemboxes: List[Itembox]

@dataclass
class GameSetup:
    projector_resolution: ProjectorResolution
    track: Track
    objects: GameSetupObjects
    timestamp: int
