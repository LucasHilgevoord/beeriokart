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
        self._setup_done = False
        self._cornerDetector = CornerDetector()

    async def _setup(self):
        # For debugging purposes, we can skip user input
        debug = True

        print("[SETUP] Starting input requests..")
        player_count = self.controller.default_game_config.max_players if debug else await self.request_player_count()
        self.controller.game.players = self.create_players(player_count)

        selected_map = self.controller.default_game_config.selected_map if debug else await self.request_map_selection()
        self.controller.game.track = self.controller.tracks[selected_map - 1]

        lap_count = self.controller.default_game_config.lap_count if debug else await self.request_lap_count()
        self.controller.game.lap_count = lap_count
        print("[SETUP] Setup input requests complete..")

        print("[SETUP] Creating GameSetup")
        setup = GameSetup(
            projector_resolution=self.controller.default_game_config.projector_resolution,
            lap_count=self.controller.game.lap_count,
            track=self.controller.game.track,
            objects=GameSetupObjects(
                players=self.controller.game.players,
                itemboxes=self.controller.game.track.itemboxes
            ),
            timestamp=int(datetime.datetime.now().timestamp())
        )
        print(setup)

        print("[SETUP] Sending game setup")
        await self.controller.server.send_message_to_client(
            KnownClients.Frontend,
            {
                "event": ServerMessages.gameSetup,
                "payload": asdict(setup)
            }
        )

        # TODO: Await ACK from client that the setup is received!
        print("[SETUP] Game setup sent successfully")

        # Detect the aruco markers for kart positions
        print("[SETUP] Detecting Aruco markers for kart positions...")
        self._cornerDetector.detect_aruco_markers(self.controller)
        print("[SETUP] Aruco markers detected.")

        # Check if all karts are on the correct spot
        # TODO (Extra feature): Implement kart position verification

        # Send ready signal to frontend
        print("[SETUP] Sending ready signal to frontend...")
        await self.controller.server.send_message_to_client(
            KnownClients.Frontend, { "event": ServerMessages.gameSetupComplete }
        )

        # Mark setup as done
        print("[SETUP] complete.")
        self._setup_done = True
        self.controller.switch_state(self.controller.pre_race_state)


    async def request_player_count(self):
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
            await asyncio.sleep(0)

        print(f"Number of players selected: {player_count}")
        return player_count

    def create_players(self, count):
        players = []
        for _id in range(1, count + 1):
            kart = Kart(id=_id)
            player = Player(id=_id, kart=kart)
            players.append(player)

        return players

    async def request_map_selection(self):
        print("a")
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
            await asyncio.sleep(0)

        print(f"Map selected: {map_selection}")
        return map_selection

    async def request_lap_count(self):
        lap_count = self.controller.game_config.lap_count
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
            await asyncio.sleep(0)
        print(f"Number of laps selected: {lap_count}")
        return lap_count

    def on_enter(self):
        print("[State] - Entering Setup State")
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