import time
from typing import List
from models.game_objects.itembox import Itembox
from models.game_objects.positionNode import PositionNode
from utils.types import Vector2D
from models.game_objects.track import Track
from states.pre_race_state import PreRaceState
from states.racing_state import RacingState
from utils.file_loader import load_json_as
from models.game_state import GameConfig, GameState
from states.end_state import EndState
from states.initialization_state import InitializationState
from states.setup_state import SetupState

class GameController:
    def __init__(self, base_dir):
        self.base_dir = base_dir
        self.camera = None
        self.server = None

        self.state = None
        self.mask = None
        self.tranform_matrix = None

        # Initialize data
        self.reset_game()
        self.default_game_config = self.fetch_game_config()
        resolution = (self.default_game_config.projector_resolution.width, self.default_game_config.projector_resolution.height)
        self.tracks = self.fetch_tracks(resolution)

        # Initialize States
        self.initialization_state = InitializationState(self)
        self.setup_state = SetupState(self)
        self.pre_race_state = PreRaceState(self)
        self.racing_state = RacingState(self)
        self.end_state = EndState(self)

    def reset_game(self):
        self.game = GameState()

    def fetch_tracks(self, resolution):
        tracks = load_json_as(self.base_dir, "resources/track_data.json", List[Track])

        for track in tracks:
            track.nodes = [
                PositionNode(id=node.id, position=self._unnormalize_position(node.position, resolution))
                for node in track.nodes
            ]
            track.player_start_positions = [
                PositionNode(id=node.id, position=self._unnormalize_position(node.position, resolution))
                for node in track.player_start_positions
            ]
            track.itemboxes = [
                Itembox(id=box.id, position=self._unnormalize_position(box.position, resolution))
                for box in track.itemboxes
            ]
            track.player_card_positions = [
                self._unnormalize_position(pos, resolution) for pos in (track.player_card_positions or [])
            ]

        return tracks
    
    def fetch_game_config(self):
        return load_json_as(self.base_dir, "resources/game_config.json", GameConfig)

    def switch_state(self, new_state):
        if self.state is not None:
            self.state.on_exit()
        self.state = new_state
        self.state.on_enter()

    async def run(self):
        self.switch_state(self.initialization_state)
        while True:
            await self.state.update()
            time.sleep(0.01)

    def _unnormalize_position(self, position, resolution) -> Vector2D:
        width, height = resolution
        return Vector2D(int(position.x * width), int(position.y * height))
