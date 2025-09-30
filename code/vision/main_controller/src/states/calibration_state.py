import time
from image_processing.corner_detector import CornerDetector
from states.state import State
import cv2

# TODO: Should the corner detector only return the mask so that we do not need the corner detector after the calibration state?
# This means remove the get_circuit_frame function as this would be done somewhere else the corner detector would only handle getting the mask once we have it we use it somewhere else


class CalibrationState(State):
    def __init__(self):
        self._cornerDetector = None

    def on_enter(self, controller):
        self._cornerDetector = CornerDetector()

        # Send message to frontend to turn on calibration markers
        print("Entering Calibration State")

    def on_exit(self, controller):
        # Remove corner detector from memory
        self._cornerDetector = None
        print("Exiting Calibration State")

    def handle(self, message, data):
        # Handle message from frontend declaring markers are now enabled

        # Handle message from frontend declaring markers are now disabled
        pass

    def update(self, controller):
        while controller.mask is None:
            # Perform corner detection
            frame = controller._camera.generate_frame()
            frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)

            if frame is None:
                time.sleep(0.01)
                return

            circuit_frame, controller.mask = self._cornerDetector.get_circuit_mask(frame)
            controller._stream.push_frame(circuit_frame) # Debug
        
        print("Corner mask found switching to Idle state")
        controller.switch_state(controller.idle_state)