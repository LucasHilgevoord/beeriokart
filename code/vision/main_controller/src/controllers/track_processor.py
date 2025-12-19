from copy import deepcopy
import math
import time
from typing import List
from communication.game_server import GameServer
from controllers.item_manager import ItemManager
from models.game_objects.checkpoint import Checkpoint
from models.game_objects.item import Item
from models.game_objects.itembox import Itembox
from models.game_objects.player import Player
from models.game_objects.track import Track
from models.game_state import GameConfig
from communication.canbus import CanBus
from utils.constants import KnownClients, ServerMessages
from utils.types import Vector2D
from controllers.audio_controller import AudioController
from utils.constants import AudioSounds

class TrackProcessor:
	def __init__(self):
        self.audio = AudioController()

    def setup(self, players: list[Player], 
              track: Track, 
              item_manager: ItemManager, 
              max_items_in_inventory: int,
              lap_count: int):
        self.players = players
        self.track = track
        self.item_manager = item_manager
        self.max_items_in_inventory = max_items_in_inventory
        self.lap_count = lap_count
        self.can_bus = CanBus()

        # Build checkpoint lines
        self.checkpoints: list[Checkpoint] = self.track.checkpoints
        self._build_checkpoints()

        self._scheduled_itembox_respawns: dict[int, float] = {}
        self._last_active_itemboxes_state: List[Itembox] = deepcopy(track.itemboxes)
        self.allPlayersFinished: bool = False
        self.firstPlayerOnFinalLap: bool = False
        self.game_server = GameServer()


    def update(self, delta_time: float):
        self._check_itembox_respawns()
        self._update_stunned_players(delta_time)


    def _update_stunned_players(self, delta_time: float):
        """ Update stun countdown for players """
        for player in self.players:
            if player.kart.stun_countdown_in_ms > 0:
                player.kart.stun_countdown_in_ms -= int(delta_time * 1000)
                if player.kart.stun_countdown_in_ms <= 0:
                    player.kart.stun_countdown_in_ms = 0
                    player.kart.is_force_stop = False
                    self.can_bus.send_controls(player)
                    print(f"Player {player.id} is no longer stunned.")


    def _build_checkpoints(self):
        """ Build lines for each checkpoint based on position and width """
        if not self.checkpoints and len(self.checkpoints) <= 1:
            return

        for checkpoint in self.checkpoints:
            if checkpoint.position is None:
                continue

            prev_node: Checkpoint = self.checkpoints[checkpoint.id - 1]
            next_node: Checkpoint = self.checkpoints[(checkpoint.id + 1) % len(self.checkpoints)]

            # Calculate direction vector of the checkpoint to the next node
            dir_x = next_node.position.x - prev_node.position.x
            dir_y = next_node.position.y - prev_node.position.y
            length = math.hypot(dir_x, dir_y)

            if length == 0:
                continue

            # Normalize direction vector
            dir_x /= length
            dir_y /= length

            # Calculate perpendicular vector
            perp_x = -dir_y
            perp_y = dir_x

            # Calculate line start and end points
            half_width = checkpoint.width / 2
            checkpoint.line_start = Vector2D(
                checkpoint.position.x + perp_x * half_width,
                checkpoint.position.y + perp_y * half_width
            )
            checkpoint.line_end = Vector2D(
                checkpoint.position.x - perp_x * half_width,
                checkpoint.position.y - perp_y * half_width
            )


    def on_itembox_collected(self, player: Player, itembox: Itembox):
        self.audio.play_sound(AudioSounds.itembox_hit)
        # TODO: Maybe add raffle sound with a time span until item is received
        itembox.is_active = False

        # Give the player a random item if they have space
        if len(player.item_inventory) < self.max_items_in_inventory:
            self.item_manager.give_random_item(player)

        # Scedule a respawn
        respawn_time = time.time() + 5.0
        self._scheduled_itembox_respawns[itembox.id] = respawn_time

        print(f"Itembox collected player: {player.id}, itembox: {itembox.id}")


    async def on_checkpoint_crossed(self, player: Player, checkpoint_id: int):
        """ Handle player crossing a checkpoint """
        player.current_checkpoint_index = checkpoint_id
        if checkpoint_id == 0:
            await self._on_player_crossed_finish_line(player)
        # print(f"Player {player.id} crossed checkpoint {checkpoint_id}, lap {player.current_lap}")


    def _check_itembox_respawns(self):
        """Reactivate itemboxes"""
        now = time.time()

        for box_id, respawn_time in list(self._scheduled_itembox_respawns.items()):
            if now >= respawn_time:
                # Reactivate the itembox
                box = next((b for b in self.track.itemboxes if b.id == box_id), None)
                if box is not None:
                    box.is_active = True
                    print(f"Itembox {box_id} respawned.")

                # Remove from schedule
                del self._scheduled_itembox_respawns[box_id]
        

    async def _on_player_crossed_finish_line(self, player: Player):
        if (player.current_lap + 1) >= self.lap_count:
            print(f"Player {player.id } finished the race!")
            await self.game_server.send_message_to_client(
                KnownClients.Frontend,
                {
                    "event": ServerMessages.playerFinished,
                    "payload": {"playerId": player.id},
                },
            )
            player.is_finished = True

            if not self.firstPlayerOnFinalLap and self.lap_count > 2:
                self.firstPlayerOnFinalLap = True
                self.audio.play_sound(AudioSounds.final_lap)

            # Check if all players have finished
            all_finished = all(p.is_finished for p in self.players)
            if all_finished:
                print("All players have finished the race!")
                await self.game_server.send_message_to_client(
                    KnownClients.Frontend,
                    {
                        "event": ServerMessages.allPlayersFinished,
                        "payload": {},
                    },
                )
                self.audio.play_sound(AudioSounds.finish)
                self.allPlayersFinished = True
        else:
            player.current_lap += 1
            print(f"Player {player.id} started lap {player.current_lap}")


    def on_player_out_of_bounds(self, player: Player, out_of_bounds: bool):
        player.kart.is_slowed = out_of_bounds
        self.can_bus.send_controls(player)


    def on_item_collision(self, player: Player, item: Item):
        print(f"Player {player.id} collided with item {item.name}")
        self.item_manager.on_item_hit(player, item)

    def get_updated_itemboxes(self) -> List[Itembox]:
        if self.track.itemboxes != self._last_active_itemboxes_state: 
            self._last_active_itemboxes_state = deepcopy(self.track.itemboxes) 
            return self.track.itemboxes
        return []