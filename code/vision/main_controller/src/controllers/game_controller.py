import threading
import time
import cv2
from states.calibration_state import CalibrationState
from states.end_state import EndState
from states.idle_state import IdleState
from states.playing_state import PlayingState
from states.setup_state import SetupState

class GameController:
    def __init__(self):
        self.camera = None
        self.server = None

        self.state = None
        self.mask = None
        self.tranform_matrix = None
        self.setup_state = SetupState()
        self.calibration_state = CalibrationState()
        self.idle_state = IdleState()
        self.playing_state = PlayingState()
        self.end_state = EndState()

    def switch_state(self, new_state):
        if self.state is not None:
            self.state.on_exit(self)
        self.state = new_state
        self.state.on_enter(self)

    async def run(self):
        self.switch_state(self.setup_state)
        while True:
            await self.state.update(self)
            time.sleep(0.01)