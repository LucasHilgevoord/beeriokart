import time
from typing import List
import os
import tkinter as tk
from controllers.mouse_input_handler import MouseInputHandler
from controllers.track_observer import TrackObserver
from controllers.track_visualizer import TrackVisualizer
from controllers.track_simulator import TrackSimulator
from models.game_objects.kart import Kart
from models.game_objects.player import Player
from models.game_objects.track import Track
from models.game_state import GameConfig, GameState
from utils.file_loader import load_json_as

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class MainApp:
    enable_mouse_control = False

    def __init__(self):
        self.fetch_data()
        self.setup_game()
        pass

    def fetch_data(self):
        # Load in the game config and track data
        self.game_config = load_json_as(BASE_DIR, "resources/game_config.json", GameConfig)
        self.track_data = load_json_as(BASE_DIR, "resources/track_data.json", List[Track])
        self.track = self.track_data[0]

    def setup_game(self):
        # Create the players and their karts
        self.players: List[Player] = []
        player_count = 2
        for i in range(player_count):
            kart = Kart(id=i)
            player = Player(id=i, kart=kart)
            self.players.append(player)

        # Initialize the game state
        self.game_state = GameState(
            track = self.track,
            lap_count = self.game_config.max_laps,
            players = self.players
        )

        # Create input handler to handle mouse input
        self.input_handler = MouseInputHandler()

        # Create the track simulator to simulate player positions
        self.simulator = TrackSimulator(players=self.game_state.players, track=self.game_state.track, input_handler=self.input_handler)
        self.simulator.place_players_at_start()
        
        # Create the track observer
        self.observer = TrackObserver(
            players=self.game_state.players,
            track=self.game_state.track,
        )

        # Visualize the track in the window
        self.root_tk = tk.Tk()
        self.root_tk.resizable(False, False)
        svg_path = os.path.join(BASE_DIR, "assets/tracks", self.track.svg)
        self.track_visualizer = TrackVisualizer(self.root_tk, svg_path, self.game_config.projector_resolution.width, self.game_config.projector_resolution.height, self.game_state.track)
        self.track_visualizer.draw_players(self.game_state.players)

        # Attach input handler to the canvas if mouse control is enabled
        if (self.input_handler is not None):
            self.input_handler.attach_canvas(self.track_visualizer.canvas)

        self.root_tk.after(5000, self._start_race)
        self.root_tk.mainloop()

    def _start_race(self):
        self._last_time = time.perf_counter()
        self.update()

    def update(self):
        now = time.perf_counter()
        dt = now - self._last_time
        self._last_time = now

        self.simulator.update(dt)
        self.observer.update()
        self.track_visualizer.update(self.game_state.players)

        self.root_tk.after(16, self.update)

if __name__ == "__main__":
    MainApp()