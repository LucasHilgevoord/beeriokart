from dataclasses import asdict, is_dataclass
from image_processing.image_formatter import ImageFormatter
from image_processing.kart_detector import KartDetector
from utils.constants import KnownClients
from states.state import State
import time

class PlayingState(State):
    def __init__(self):
        self._kartDetector = None
        self._playing = False
        self._formatter = ImageFormatter()
        self.sequence = 0

    def on_enter(self, controller):
        self._kartDetector = KartDetector()
        
        self._playing = True
        print("Entering Playing State")

    def on_exit(self, controller):
        self._kartDetector = None
        print("Exiting Playing State")

    def handle(self, message, data):
        print("Handle not implemented in state")

    async def update(self, controller):
        while self._playing:
            # Capture & preprocess frame
            frame = controller.camera.generate_frame()
            # formatted_frame = self._formatter.format_circuit_image(
            #     frame, controller.mask
            # )
            formatted_frame = self._formatter.format_perspective_circuit_image(
                frame, controller.tranform_matrix
            )


            # Detect karts and stream a debug frame
            karts_frame, karts = self._kartDetector.detect_karts(formatted_frame)
            controller.server.push_frame(karts_frame)  # Debug stream to client

            # Sequence increment
            self.sequence += 1

            # Build and send update payload (only if we have detections)
            if karts:
                ## TODO: This might be slowing down everything.
                karts_payload = [
                    asdict(k) if is_dataclass(k) else vars(k) for k in karts
                ]
                print("kart payload")

                update_payload = {
                    "updates": {"karts": karts_payload},
                    "sequence": self.sequence,
                    "timestamp": int(time.time() * 1000),
                }

                await controller.server.send_message_to_client(
                    KnownClients.Frontend,
                    {
                        "event": "game:update",
                        "payload": update_payload,
                    },
                )

                print(karts)
