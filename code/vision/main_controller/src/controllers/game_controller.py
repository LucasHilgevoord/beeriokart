from threading import Thread
from typing import List
from utils.constants import AudioMusic
from communication.canbus import CanBus
from controllers.track_processor import TrackProcessor
from controllers.track_observer import TrackObserver
from controllers.item_manager import ItemManager
from communication.game_server import GameServer
from controllers.camera_controller import CameraController
from controllers.audio_controller import AudioController
from controllers.track_simulator import TrackSimulator
from models.game_objects.item import Item
from states.state import State
from utils.geometry import unnormalize_position
from models.game_objects.track import Track
from states.pre_race_state import PreRaceState
from states.racing_state import RacingState
from utils.file_loader import load_json_as
from models.game_state import GameConfig, GameState
from states.post_race_state import PostRaceState
from states.initialization_state import InitializationState
from states.setup_state import SetupState
from queue import Empty, Queue
import asyncio
from dacite import Config



class GameController:
    def __init__(self, base_dir):
        self.base_dir = base_dir
        self.camera: CameraController | None = None
        self.server: GameServer | None = None
        self.audio: AudioController | None = None
        self.canbus = CanBus()
        self.canbus_thread = None
        self.q = Queue()

        ## This is so I can stop the main loop
        self.running = True

        self.state: State | None = None
        self.tranform_matrix = None

        # Initialize data
        self.reset_game()
        self.default_game_config: GameConfig = self.fetch_game_config()
        self.tracks: List[Track] = self.fetch_tracks()
        self.items: List[Item] = self.fetch_items()

        self.use_simulator = self.default_game_config.use_simulator

        self.item_manager = ItemManager(self.canbus)
        self.track_processor = TrackProcessor()
        self.track_observer = TrackObserver()
        self.track_simulator = TrackSimulator()

        # Initialize States
        self.initialization_state = InitializationState(self)
        self.setup_state = SetupState(self)
        self.pre_race_state = PreRaceState(self)
        self.racing_state = RacingState(self)
        self.post_race_state = PostRaceState(self)

    def reset_game(self):
        self.game = GameState()

    def fetch_items(self) -> List[Item]:
        items = load_json_as(self.base_dir, "resources/item_config.json", List[Item])
        return items


    
    def fetch_tracks(self) -> List[Track]:
        cfg = Config(strict=True,cast=[AudioMusic])
        tracks = load_json_as(self.base_dir, "resources/track_config.json", List[Track], config=cfg)
        if not tracks:
            print("No tracks found in track_config.json")
            return tracks

        resolution = self.default_game_config.projector_resolution

        # Unnormalize positions
        for track in tracks:
            track: Track
            for checkpoint in track.checkpoints:
                if checkpoint.position is not None:
                    checkpoint.position = unnormalize_position(checkpoint.position, resolution)
            
            for i, start_position in enumerate(track.player_start_positions or []):
                if start_position is not None:
                    track.player_start_positions[i] = unnormalize_position(start_position, resolution)
            
            for box in track.itemboxes:
                if box.position is not None:
                    box.position = unnormalize_position(box.position, resolution)

            track.player_card_positions = [
                unnormalize_position(card_pos, resolution) if card_pos is not None else None
                for card_pos in (track.player_card_positions or [])
            ]

        return tracks
    
    def fetch_game_config(self) -> GameConfig:
        game_config = load_json_as(self.base_dir, "resources/game_config.json", GameConfig)
        assert isinstance(game_config, GameConfig), "Expected GameConfig but got a list"
        return game_config

    def switch_state(self, new_state: State):
        if self.state is not None:
            self.state.on_exit()

        self.state = new_state
        if self.state is not None:
            self.state.on_enter()


    def compute_canbus_received(self):
        try:
            player_id, item_btn = self.q.get(timeout=0.01)
        except Empty:
            return
        
        print("Received canbus message player: ", player_id, "Itembtn: ", item_btn)

        if player_id > 3 or player_id < 0:
            print(f"Received invalid player id from canbus: {player_id}")
            return

        # Get the single player with the matching id
        print("Received canbus message player: ", player_id, "Itembtn: ", item_btn)
        player = next((p for p in self.game.players if p.id == player_id), None)
        if player:
            player.item_button_pressed = item_btn


    async def run(self):
            self.switch_state(self.initialization_state)
            self.canbus_thread = Thread(target=self.canbus.receive_message, args=(self.q,), daemon=True)
            self.canbus_thread.start()
            
            while self.running:
                if self.state is not None:
                    await self.state.update()
            await asyncio.sleep(0.01)  # non-blocking sleep

    def stop(self):
        self.canbus.stop()
        self.camera.stop()
        print("Shutdown Canbus")

        if self.canbus_thread:
            self.canbus_thread.join(timeout=2.0)