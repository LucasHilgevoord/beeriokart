from dataclasses import asdict
import datetime
import threading
import time
import asyncio
from controllers.camera_controller import CameraController
from states.state import State
from utils.constants import KNOWN_CLIENTS
from communication.game_server import GameServer

class SetupState(State):
    def __init__(self):
        self._setup_done = False

    async def _setup(self, controller):
        # Start camera and streaming
        controller.camera = CameraController(resolution=(1280, 720))
        controller.camera.start()

        controller.server = GameServer()
        controller.server.run()

        while not controller.server.is_client_connected(KNOWN_CLIENTS[0]):
            time.sleep(1)
        print(f"Client {KNOWN_CLIENTS[0]} connected!")

        # TODO: Add ACK
        print(f"Sending game setup")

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

    def update(self, controller):
        while not self._setup_done:
            print(".", end="", flush=True)
            time.sleep(1)

        controller.switch_state(controller.calibration_state)
