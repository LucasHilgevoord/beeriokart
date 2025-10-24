import time
import datetime
from states.calibration_state import CalibrationState
from states.end_state import EndState
from states.idle_state import IdleState
from states.playing_state import PlayingState
from states.setup_state import SetupState
from utils.types import GameSetup, GameSetupObjects, ItemBox, Kart, Track, TrackDimensions, Vector2D

class GameController:
    def __init__(self, base_dir):
        self.base_dir = base_dir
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
        # TODO: TESTING
        self.gameSetup = GameSetup(
            track=Track(
                id=1,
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