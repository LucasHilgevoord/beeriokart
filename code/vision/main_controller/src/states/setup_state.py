from dataclasses import asdict
import datetime
import asyncio
from models.game_updates.game_setup import GameSetup, GameSetupObjects
from models.game_objects.kart import Kart
from models.game_objects.player import Player
from image_processing.corner_detector import CornerDetector
from states.state import State
from utils.constants import KnownClients, ServerMessages

class SetupState(State):
    def __init__(self, controller):
        super().__init__(controller)
        self._cornerDetector = CornerDetector()

    async def _setup(self):
        print("[SETUP] - Starting input requests..")
        config = self.controller.default_game_config
        use_default = config.use_default_setup

        player_count = (
            self.request_player_count()
            if not config.use_default_setup
            else (
                config.default_simulation_player_count
                if config.use_simulator
                else config.default_player_count
            )
        )
        self.controller.game.players = self.create_players(player_count)

        selected_map = self.controller.default_game_config.selected_map if use_default else self.request_map_selection()
        self.controller.game.track = self.controller.tracks[selected_map - 1]

        self.controller.game.lap_count = self.controller.default_game_config.lap_count if use_default else self.request_lap_count()
        print("[SETUP] - Setup input requests complete..")

        print("[SETUP] - Creating GameSetup")
        setup = GameSetup(
            projector_resolution=self.controller.default_game_config.projector_resolution,
            lap_count=self.controller.game.lap_count,
            countdown_duration=self.controller.default_game_config.countdown_duration,
            track=self.controller.game.track,
            objects=GameSetupObjects(
                players=self.controller.game.players,
                itemboxes=self.controller.game.track.itemboxes
            ),
            timestamp=int(datetime.datetime.now().timestamp())
        )

        print("[SETUP] - Setting up Track Processor...")
        # Create the track processor to process track data 
        # NOTE: Has to be done before setup message to include checkpoints in track
        self.controller.track_processor.setup(
            players=self.controller.game.players,
            track=setup.track,
            item_manager=self.controller.item_manager,
            max_items_in_inventory=self.controller.default_game_config.max_items_in_inventory,
            lap_count=setup.lap_count
        )

        print(setup)
        print("[SETUP] - Sending game setup")
        await self.controller.server.send_message_to_client(
            KnownClients.Frontend,
            {
                "event": ServerMessages.gameSetup,
                "payload": asdict(setup)
            }
        )
        print("[SETUP] - Game setup sent successfully")

        print("[SETUP] - Detecting Aruco markers for kart positions...")
        self._cornerDetector.detect_aruco_markers(self.controller)
        print("[SETUP] - Aruco markers detected.")
        
        # Create the track observer
        print("[SETUP] - Setting up Track Observer...")
        self.controller.track_observer.setup(
            players=self.controller.game.players,
            track=setup.track,
            item_manager=self.controller.item_manager,
            game_config=self.controller.default_game_config,
            track_processor=self.controller.track_processor
        )

        print("[SETUP] - Setting up Item Manager...")
        self.controller.item_manager.setup(
            available_items=self.controller.items,
            players=self.controller.game.players
        )

        # Check if all karts are on the correct spot
        # TODO (Extra feature): Implement kart position verification

        print("[SETUP] - Sending ready signal to frontend...")
        await self.controller.server.send_message_to_client(
            KnownClients.Frontend, { "event": ServerMessages.gameSetupComplete }
        )

        print("[SETUP] - Complete.")
        self._setup_done = True
        self.controller.switch_state(self.controller.pre_race_state)


    def request_player_count(self):
        max_players = self.controller.default_game_config.max_players
        while True:
            try:
                user_input = input(f"Enter number of players (1-{max_players}): ").strip()
                if not user_input.isdigit():
                    print("Please enter a number.")
                    continue

                player_count = int(user_input)
                if 1 <= player_count <= max_players:
                    break
                else:
                    print(f"Please enter a valid number between 1 and {max_players}.")
            except ValueError:
                print(f"Invalid input. Please enter a number between 1 and {max_players}.")

        print(f"Number of players selected: {player_count}")
        return player_count

    def create_players(self, count):
        players = []
        for _id in range(count):
            kart = Kart(id=_id)
            player = Player(id=_id, kart=kart)
            players.append(player)
        return players

    def request_map_selection(self):
        total_maps = len(self.controller.tracks)
        while True:
            try:
                user_input = input(f"Select map (1-{total_maps}): ").strip()
                if not user_input.isdigit():
                    print("Please enter a number.")
                    continue

                map_selection = int(user_input)
                # TODO: When the user types 'maps' we should list available maps

                if 1 <= map_selection <= total_maps:
                    break
                else:
                    print("Please enter a valid map number (1-2).")
            except ValueError:
                print("Invalid input. Please enter a number between 1 and 2.")

        print(f"Map selected: {map_selection}")
        return map_selection

    def request_lap_count(self):
        lap_count = self.controller.default_game_config.lap_count
        while True:
            try:
                user_input = input(f"Enter number of laps (1-{lap_count}): ").strip()
                if not user_input.isdigit():
                    print("Please enter a number.")
                    continue

                lap_count = int(user_input)
                if 1 <= lap_count <= lap_count:
                    break
                else:
                    print(f"Please enter a valid number between 1 and {lap_count}.")
            except ValueError:
                print(f"Invalid input. Please enter a number between 1 and {lap_count}.")
        print(f"Number of laps selected: {lap_count}")
        return lap_count

    def on_enter(self):
        print("[State] - Entering Setup State")
        self._setup_done = False
        loop = asyncio.get_running_loop()
        self._setup_task = loop.create_task(self._setup())

    def on_exit(self):
        print("[State] - Exiting Setup State")
        if self._setup_task and not self._setup_task.done():
            self._setup_task.cancel()

    async def update(self):
        while not self._setup_done:
            print(".", end="", flush=True)
            await asyncio.sleep(1)