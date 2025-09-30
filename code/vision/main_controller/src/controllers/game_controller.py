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
        self._camera = None
        self._stream = None
        self._streamThread = None

        self.state = None
        self.mask = None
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

    def run(self):
        self.switch_state(self.setup_state)
        while True:
            self.state.update(self)
            time.sleep(0.01)

    def testLoop(self):
        try:
            from controllers.camera_controller import CameraController
            from controllers.video_streaming import VideoStreaming
            from image_processing.kart_detector import KartDetector
            from image_processing.corner_detector import CornerDetector

            camera = CameraController(resolution=(1280, 720))
            stream = VideoStreaming(resolution=(1280, 720))
            streamThread = threading.Thread(target=stream.start_streaming)
            kartDetector = KartDetector()
            cornerDetector = CornerDetector()

            # Start camera and streaming
            camera.start()
            streamThread.start()

            while True:
                frame = camera.generate_frame()
                frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)

                if frame is None:
                    time.sleep(0.01)
                    continue

                circuit_frame = cornerDetector.get_circuit_frame(frame)
                stream.push_frame(circuit_frame)

                # karts = kartDetector.detect_karts(frame)
                # print(f"Detected {len(karts)} karts")

                time.sleep(0.01)
        except Exception as e:
            print(f"Error occurred: {e}")
        finally:
            # Always stop camera and streaming to release resources
            camera.stop()
            if streamThread.is_alive():
                streamThread.join()
            print("Camera and streaming stopped safely.")