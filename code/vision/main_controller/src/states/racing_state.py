import asyncio
from dataclasses import asdict, is_dataclass
import os
from image_processing.image_formatter import ImageFormatter
from image_processing.kart_detector import KartDetector
from image_processing.boundary_detector import BoundaryDetector
from utils.constants import KnownClients, ServerMessages
from states.state import State
import time

class RacingState(State):
    def __init__(self, controller):
        super().__init__(controller)

        self._kartDetector = None
        self._playing = False
        self._formatter = ImageFormatter()
        self.sequence = 0

    async def _setup(self):
        print("[RACING] - Initializing Kart Detector")
        # Initialize kart detector
        self._kartDetector = KartDetector()
        svg_folder = os.path.join(self.controller.base_dir, "assets/tracks")
        self._boundaryDetector = BoundaryDetector(svg_folder)

        res = (self.controller.game_config.projector_resolution.width, self.controller.game_config.projector_resolution.height)
        print(res)
        self._boundaryDetector.detect_boundaries(
            resolution=res,
            map_svg=self.controller.game.track.svg)
        
        # Send a signal to the frontend that we will start the game!
        print("[RACING] Sending ready signal to frontend...")
        await self.controller.server.send_message_to_client(
            KnownClients.Frontend, { "event": ServerMessages.gameStart }
        )

        # TODO: Remove Forcestop on all karts

    def on_enter(self):
        print("[State] - Entering Playing State")
        loop = asyncio.get_running_loop()
        self._setup_task = loop.create_task(self._setup())
        self._playing = True

    async def on_exit(self):
        print("[State] - Exiting Playing State")
        self._kartDetector = None
        if self._setup_task and not self._setup_task.done():
            self._setup_task.cancel()
            try:
                await self._setup_task
            except asyncio.CancelledError:
                pass

    async def update(self):
        while self._playing:
            # Capture & preprocess frame
            frame = self.controller.camera.generate_frame()
            formatted_frame = self._formatter.format_perspective_circuit_image(
                frame, self.controller.tranform_matrix
            )
            
            # Detect karts and stream a debug frame
            karts_frame, karts = self._kartDetector.detect_karts(formatted_frame)
            boundary_frame = self._boundaryDetector.draw_boundaries(karts_frame)
            self.controller.server.push_frame(boundary_frame)

            # Sequence increment
            self.sequence += 1

            # TODO: Update backend PlayerKart

            if karts:
                # print(karts)
                
                for kart in karts:
                    kart.is_out_of_bounds = self._boundaryDetector.is_kart_out_of_bounds(kart.position)
                    # print(f"Kart {kart.id} out of bounds: {kart.is_out_of_bounds}")

                karts_payload = [
                    asdict(k) if is_dataclass(k) else vars(k) for k in karts
                ]

                update_payload = {
                    "updates": {"karts": karts_payload},
                    "sequence": self.sequence,
                    "timestamp": int(time.time() * 1000),
                }

                await self.controller.server.send_message_to_client(
                    KnownClients.Frontend,
                    {
                        "event": ServerMessages.gameUpdate,
                        "payload": update_payload,
                    },
                )
            time.sleep(0.05)
