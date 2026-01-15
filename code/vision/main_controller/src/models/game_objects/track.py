from dataclasses import dataclass
from typing import List
from utils.constants import AudioMusic
from models.game_objects.checkpoint import Checkpoint
from models.game_objects.itembox import Itembox
from utils.types import Vector2D

@dataclass
class Track:
    id: int
    name: str
    svg: str
    itemboxes: List[Itembox]
    background_audio: AudioMusic
    checkpoints: List[Checkpoint]
    player_start_positions: List[Vector2D]
    player_card_positions: List[Vector2D]