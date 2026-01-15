from dataclasses import dataclass
from typing import List
from utils.types import ColorRange, ProjectorResolution
from models.game_objects.player import Player
from models.game_objects.track import Track

@dataclass
class GameState:
    projector_resolution: ProjectorResolution | None = None
    track: Track | None = None
    lap_count: int | None = None
    players: List[Player] | None = None
    

@dataclass
class GameConfig:
    max_players: int
    selected_map: int
    lap_count: int
    projector_resolution: ProjectorResolution
    max_items_in_inventory: int
    max_checkpoint_skip: int
    play_sounds: bool
    use_default_setup: bool
    countdown_duration: int
    debug_mode: bool
    use_simulator: bool
    default_player_count: int
    default_simulation_player_count: int
    color_ranges: List[ColorRange]
