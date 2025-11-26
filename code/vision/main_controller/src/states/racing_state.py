import asyncio
from dataclasses import asdict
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

        resolution = self.controller.default_game_config.projector_resolution
        self._boundaryDetector.detect_boundaries(
            resolution=(resolution.width, resolution.height),
            map_svg=self.controller.game.track.svg)
        
        # Send a signal to the frontend that we will start the game!
        print("[RACING] Sending ready signal to frontend...")
        await self.controller.server.send_message_to_client(
            KnownClients.Frontend, { "event": ServerMessages.gameStart }
        )

        self._playing = True
        # TODO: Remove Forcestop on all karts

    def on_enter(self):
        print("[State] - Entering Playing State")
        loop = asyncio.get_running_loop()
        self._setup_task = loop.create_task(self._setup())

    def on_exit(self):
        print("[State] - Exiting Playing State")
        self._kartDetector = None
        if self._setup_task and not self._setup_task.done():
            self._setup_task.cancel()

    async def update(self):
        target_frame_time = 1 / 60.0
        next_frame_time = time.perf_counter()

        while self._playing:
            frame = self.controller.camera.generate_frame()
            formatted_frame = self._formatter.format_perspective_circuit_image(
                frame, self.controller.tranform_matrix
            )
            
            if self.controller.default_game_config.debug_mode:
                karts_frame, karts = self._kartDetector.detect_karts(formatted_frame, debug_mode=True)
                boundary_frame = self._boundaryDetector.draw_boundaries(karts_frame)
                self.controller.server.push_frame(boundary_frame)
            else:
                _, karts = self._kartDetector.detect_karts(formatted_frame)


            self.sequence += 1

            if karts:
                for kart in karts:
                    kart.is_out_of_bounds = self._boundaryDetector.is_kart_out_of_bounds(
                        kart.position
                    )
                
                    for player in self.controller.game.players:
                        if player.kart.id == kart.id:
                            player.kart = kart
                            break

                players_payload = [asdict(player.to_dto()) for player in self.controller.game.players]
                update_payload = {
                    "updates": {"players": players_payload},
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

            print(f"[RACING] - Frame processed {time.time()}")
            # ------------------------------------------------

            # frame pacing
            next_frame_time += target_frame_time
            now = time.perf_counter()
            sleep_time = next_frame_time - now
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
            else:
                next_frame_time = now
