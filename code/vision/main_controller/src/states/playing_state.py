from image_processing.image_formatter import ImageFormatter
from image_processing.kart_detector import KartDetector
from states.state import State

class PlayingState(State):
    def __init__(self):
        self._kartDetector = None
        self._playing = False
        self._formatter = ImageFormatter()

    def on_enter(self, controller):
        self._kartDetector = KartDetector()
        self._playing = True
        print("Entering Setup State")

    def on_exit(self, controller):
        self._kartDetector = None
        print("Exiting Setup State")

    def handle(self, message, data):
        print("Handle not implemented in state")
        pass

    def update(self, controller):
        while self._playing:
            frame = controller._camera.generate_frame()
            formatted_frame = self._formatter.format_circuit_image(frame, controller.mask)
            karts_frame, karts = self._kartDetector.detect_karts(formatted_frame)
            controller._stream.push_frame(karts_frame) # Debug
            
            if karts: 
                # TODO:Send data to the frontend for visualisation (Kart locations)
                print(karts)