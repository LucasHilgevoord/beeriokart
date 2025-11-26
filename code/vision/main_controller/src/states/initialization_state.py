import time
from controllers.camera_controller import CameraController
from states.state import State
from utils.constants import KnownClients
from communication.game_server import GameServer

class InitializationState(State):
    def __init__(self, controller):
        super().__init__(controller)

    def on_enter(self):
        print("[Initialization] - Starting system initialization...")

        # Initialize the Camera
        res =  self.controller.default_game_config.projector_resolution
        self.controller.camera = CameraController(resolution=(res.width, res.height))
        self.controller.camera.start()

        # Initialize Game Server
        self.controller.server = GameServer(enable_debug_stream=self.controller.default_game_config.debug_mode)
        self.controller.server.run()

        # Initialize CanBus
        ## TODO: Initialize CanBus here
        ## TODO: Wait for succesfull CanBus connection

        # Initialize Audio Manager
        ## TODO: Initialize Audio Manager here

        # Wait until the frontend is connected
        while not self.controller.server.is_client_connected(KnownClients.Frontend):
            time.sleep(1)
        print(f"Client {KnownClients.Frontend} connected!")

        print ("[Initialization] - System initialization complete.")
        self.controller.switch_state(self.controller.setup_state)

    def on_exit(self):
        print("[State] - Exiting initialization state")

    def handle(self, message, data):
        print("Handle not implemented in state")

    async def update(self):
        pass