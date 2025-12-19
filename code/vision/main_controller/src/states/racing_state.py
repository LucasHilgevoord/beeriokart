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
        self._use_simulator = controller.default_game_config.use_simulator

        self._kartDetector = None
        self._formatter = ImageFormatter()
        self.sequence = 0

    async def _setup(self):
        print("[RACING] - Initializing Kart detector...")
        if self.controller.game.players is None or self.controller.game.track is None:
            print("[RACING] - Error: Game players or track not set up!")
            return

        if (self._use_simulator):
            self.controller.track_simulator.setup(
                self.controller.game.players,
                self.controller.game.track,
                self.controller.item_manager
            )
            self.controller.track_simulator.place_players_at_start()
        else:
            self._kartDetector = KartDetector(
                player_count=len(self.controller.game.players), 
                color_ranges=self.controller.default_game_config.color_ranges
                )


        svg_folder = os.path.join(self.controller.base_dir, "assets/tracks")
        self._boundaryDetector = BoundaryDetector(svg_folder)

        print("[RACING] - Initializing Out of bounds detector...")
        resolution = self.controller.default_game_config.projector_resolution
        self._boundaryDetector.detect_boundaries(
            resolution=(resolution.width, resolution.height),
            map_svg=self.controller.game.track.svg)
        
        print("[RACING] - Sending ready signal to frontend...")
        await self.controller.server.send_message_to_client(
            KnownClients.Frontend, { "event": ServerMessages.gameStart }
        )
        
        print("[RACING] - Starting background music...")
        self.controller.audio.start_music(self.controller.game.track.background_audio, loop=True)

        for player in self.controller.game.players:
            player.kart.is_force_stop = False
            self.controller.canbus.send_controls(player)

        self._playing = True


    def on_enter(self):
        print("[State] - Entering Playing State")
        self._playing = False
        loop = asyncio.get_running_loop()
        print("Created Loop:", loop)
        self.controller.track_processor.allPlayersFinished = False
        self._setup_task = loop.create_task(self._setup())

    def on_exit(self):
        print("[State] - Exiting Playing State")
        self._kartDetector = None
        self.controller.audio.stop_music()
        if self._setup_task and not self._setup_task.done():
            self._setup_task.cancel()

    async def update(self):
        # Prevents update hijacking the event loop
        await asyncio.sleep(0.1) 

        while self._playing:
            self.controller.compute_canbus_received()
            target_frame_time = 1 / 30.0
            next_frame_time = time.perf_counter()

            karts = []
            if self.controller.default_game_config.use_simulator:
                self.controller.track_simulator.update(target_frame_time)

                # TODO: Currently it the simulator sets the updated kart directly in the player, the detector returns the kart.
                karts = [player.kart for player in self.controller.game.players if player.kart is not None]
            else:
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

            # Update all the managers
            await self.controller.track_observer.update()
            self.controller.track_processor.update(target_frame_time)
            self.controller.item_manager.update(target_frame_time)

            # Next sequence
            if karts:
                for kart in karts:
                    if kart.position is None:
                        continue
                    
                    for player in self.controller.game.players:
                        if player.kart.id == kart.id:
                            previous_out_of_bound = bool(player.kart.is_out_of_bounds)
                            player.kart.position = kart.position
                            player.kart.is_out_of_bounds = self._boundaryDetector.is_kart_out_of_bounds(
                                player.kart.position
                            )

                            if player.kart.is_out_of_bounds != previous_out_of_bound:
                                self.controller.track_processor.on_player_out_of_bounds(player, player.kart.is_out_of_bounds)
                    
                            if player.item_button_pressed:
                                self.controller.item_manager.use_item(player, None)
                            player.kart.previous_out_of_bounds = kart.is_out_of_bounds
                            break

                await self.controller.server.send_message_to_client(
                    KnownClients.Frontend,
                    {
                        "event": ServerMessages.gameUpdate,
                        "payload": self.create_update_payload(),
                    },
                )

            # Frame pacing
            next_frame_time += target_frame_time
            now = time.perf_counter()
            sleep_time = next_frame_time - now
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
            else:
                next_frame_time = now


            # When all players finish, switch to post race
            if (self.controller.track_processor.allPlayersFinished):
                self._playing = False
                self.controller.switch_state(self.controller.post_race_state)
                break
        return    

    def create_update_payload(self):
        self.sequence += 1

        player_dtos = [
            player.to_dto(self.controller.track_observer.get_checkpoint_pos_by_id(player.current_checkpoint_index)) 
            for player in self.controller.game.players
        ]
        players_payload = [asdict(dto) for dto in player_dtos]
        updates = {"players": players_payload}

        items = self.controller.item_manager.get_updated_items()
        if items is not None:
            item_dtos = [item.to_dto() for item in items]
            items_payload = [asdict(dto) for dto in item_dtos]
            updates["items"] = items_payload

        itemboxes = self.controller.track_processor.get_updated_itemboxes()
        if itemboxes:
            itemboxes_payload = [asdict(itembox) for itembox in itemboxes]
            updates["itemboxes"] = itemboxes_payload

        return {
            "updates": updates,
            "sequence": self.sequence,
            "timestamp": int(time.time() * 1000),
        }
