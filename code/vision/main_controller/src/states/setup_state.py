from dataclasses import asdict
import datetime
import threading
import time
import asyncio
from controllers.camera_controller import CameraController
from states.state import State
from utils.constants import KNOWN_CLIENTS
from communication.game_server import GameServer
from utils.types import GameSetup, GameSetupObjects, ItemBox, Kart, Track, TrackDimensions, Vector2D


class SetupState(State):
    def __init__(self):
        self._setup_done = False

    # TODO: TESTING
    gameSetup = GameSetup(
        track=Track(
            id=1,
            name="Circuit 01",
            svgName="circuit-01.svg",
            dimensions=TrackDimensions(
                width=1920,
                height=1080,
                centerPos=Vector2D(x=1920/2, y=1080/2),
            ),
            lapCount=3,
        ),
        objects=GameSetupObjects(
            karts=[
                Kart(id=0, playerId=1, position=Vector2D(x=800, y=860), rotation=90, color= 0x00FF00),
                Kart(id=1, playerId=2, position=Vector2D(x=720, y=960), rotation=90, color= 0xFF0000),
                Kart(id=2, playerId=3, position=Vector2D(x=640, y=860), rotation=90, color= 0x0000FF),
                Kart(id=3, playerId=4, position=Vector2D(x=560, y=960), rotation=90, color= 0xFFFF00),
            ],
            itemBoxes=[
                ItemBox(id=0, position=Vector2D(x=90,  y=540), isActive=1),
                ItemBox(id=1, position=Vector2D(x=230, y=540), isActive=1),
            ],
        ),
        sequence=0,
        timestamp=int(datetime.datetime.now().timestamp()),
    )

    async def _setup(self, controller):
        # Start camera and streaming
        controller.camera = CameraController(resolution=(1920, 1080))
        controller.camera.start()

        controller.server = GameServer()
        controller.server.run()

        while not controller.server.is_client_connected(KNOWN_CLIENTS[0]):
            time.sleep(1)
        print(f"Client {KNOWN_CLIENTS[0]} connected!")

        # TODO: Add ACK
        print(f"Sending game setup")
        await controller.server.send_message_to_client(
            KNOWN_CLIENTS[0],
            {
                "event": "game:setup",
                "payload": asdict(self.gameSetup)
            }
        )

        # Mark setup as done
        self._setup_done = True


    def on_enter(self, controller):
        print("Entering Setup State")
        # Start background thread for setup for now instant setup finish
        setup_thread = threading.Thread(
            target=lambda: asyncio.run(self._setup(controller))
        )
        setup_thread.start()

    def on_exit(self, controller):
        print("Exiting Setup State")

    def handle(self, message, data):
        print("Handle not implemented in state")

    async def update(self, controller):
        while not self._setup_done:
            print(".", end="", flush=True)
            time.sleep(1)

        controller.switch_state(controller.calibration_state)