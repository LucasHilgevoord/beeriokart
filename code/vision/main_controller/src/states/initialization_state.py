import time
from controllers.camera_controller import CameraController
from states.state import State
from utils.constants import AudioMusic, AudioSounds, KnownClients
from communication.game_server import GameServer
from controllers.audio_controller import AudioController

# Testing imports
from models.game_objects.kart import Kart
from models.game_objects.player import Player


class InitializationState(State):
    def __init__(self, controller):
        super().__init__(controller)

    def on_enter(self):
        print("[Initialization] - Starting system initialization...")

        # Initialize CanBus
        if self.controller.canbus.connect():
            print("CanBus connected.")
        else:
            print("Failed to connect CanBus.")
            return

        kart: Kart = Kart(id=0, is_force_stop=False, is_boosting= False)
        player: Player = Player(id=0, kart=kart)
        self.controller.canbus.send_controls(player=player)
        time.sleep(5)

        while True:
            kart.is_force_stop = True
            self.controller.canbus.send_controls(player=player)
            time.sleep(5)

            kart.is_force_stop = False
            self.controller.canbus.send_controls(player=player)
            time.sleep(5)

            kart.is_boosting = True
            self.controller.canbus.send_controls(player=player)
            time.sleep(5)

            kart.is_boosting = False
            self.controller.canbus.send_controls(player=player)
            time.sleep(5)

            kart.is_slowed = True
            self.controller.canbus.send_controls(player=player)
            time.sleep(5)

            kart.is_slowed = False
            self.controller.canbus.send_controls(player=player)
            time.sleep(5)


        return

        # Initialize the Camera
        res =  self.controller.default_game_config.projector_resolution
        self.controller.camera = CameraController(resolution=(res.width, res.height))
        self.controller.camera.start()
        print("[Initialization] - Camera initialized.")

        # Initialize audio manager
        self.controller.audio = AudioController(enabled=self.controller.default_game_config.play_sounds)
        self.controller.audio.load_sound(AudioSounds.race_start, self.controller.base_dir + "/assets/sounds/racestart.wav")
        self.controller.audio.load_sound(AudioSounds.countdown, self.controller.base_dir + "/assets/sounds/countdown.wav")
        self.controller.audio.load_music(AudioMusic.goldmine, self.controller.base_dir + "/assets/music/goldmine.mp3")
        print("[Initialization] - Audio system initialized.")

        # Initialize Game Server
        self.controller.server = GameServer(enable_debug_stream=self.controller.default_game_config.debug_mode)
        self.controller.server.run()

        # Initialize CanBus
        if self.controller.canbus.connect():
            print("CanBus connected.")
        else:
            print("Failed to connect CanBus.")
            return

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