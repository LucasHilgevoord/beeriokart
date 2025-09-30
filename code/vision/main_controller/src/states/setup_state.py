import threading
import time
from controllers.camera_controller import CameraController
from controllers.video_streaming import VideoStreaming
from states.state import State

class SetupState(State):
    def __init__(self):
        self._setup_done = False

    def _setup(self, controller):
        controller._camera = CameraController(resolution=(1280, 720))
        controller._stream = VideoStreaming(resolution=(1280, 720))
        controller._streamThread = threading.Thread(target=controller._stream.start_streaming)
        controller._camera.start()
        controller._streamThread.start()
        self._setup_done = True

    def on_enter(self, controller):
        print("Entering Setup State")
        # Start background thread for setup for now instant setup finish
        # (Checks for is stream alive, is socket connection established with frontend etc)
        setup_thread = threading.Thread(target=self._setup, args=(controller,))
        setup_thread.start()

    def on_exit(self, controller):
        print("Exiting Setup State")

    def handle(self, message, data):
        print("Handle not implemented in state")

    def update(self, controller):
        while not self._setup_done:
            print(".")
            time.sleep(1)

        controller.switch_state(controller.calibration_state)
