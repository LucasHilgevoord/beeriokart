from dataclasses import dataclass
from typing import List
from models.game_objects.itembox import Itembox
from models.game_objects.positionNode import PositionNode

@dataclass
class Track:
    id: int
    name: str
    svg: str
    itemboxes: List[Itembox]
    background_audio: str
    nodes: List[PositionNode]
    player_start_positions: List[PositionNode]