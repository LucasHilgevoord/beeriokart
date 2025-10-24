from dataclasses import asdict, is_dataclass
import os
from image_processing.image_formatter import ImageFormatter
from image_processing.kart_detector import KartDetector
from image_processing.boundary_detector import BoundaryDetector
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
        svg_folder = os.path.join(controller.base_dir, "assets/tracks")
        self._boundaryDetector = BoundaryDetector(svg_folder)
        self._boundaryDetector.detect_boundaries(
            resolution=(controller.gameSetup.track.dimensions.width, 
                        controller.gameSetup.track.dimensions.height),
            map_id=controller.gameSetup.track.id)
        self._playing = True
        print("Entering Playing State")

    def on_exit(self, controller):
        self._kartDetector = None
        print("Exiting Playing State")

    async def update(self, controller):
        while self._playing:
            # Capture & preprocess frame
            frame = controller.camera.generate_frame()
            formatted_frame = self._formatter.format_perspective_circuit_image(
                frame, controller.tranform_matrix
            )

            # Detect karts and stream a debug frame
            karts_frame, karts = self._kartDetector.detect_karts(formatted_frame)
            boundary_frame = self._boundaryDetector.draw_boundaries(karts_frame)
            controller.server.push_frame(boundary_frame)

            # Build and send update payload (only if we have detections)
            self.sequence += 1
            if karts:
                for kart in karts:
                    kart.isOutOfBounds = self._boundaryDetector.is_kart_out_of_bounds(kart.position)
                    print(f"Kart {kart.id} out of bounds: {kart.isOutOfBounds}")

                
                ## TODO: This might be slowing down everything.
                karts_payload = [
                    asdict(k) if is_dataclass(k) else vars(k) for k in karts
                ]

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
            time.sleep(0.05)
