from typing import List
from controllers.item_manager import ItemManager
from controllers.track_processor import TrackProcessor
from models.game_objects.checkpoint import Checkpoint
from models.game_objects.player import Player
from models.game_objects.track import Track
from models.game_state import GameConfig
from utils.types import Vector2D
from utils.geometry import collides, do_segments_intersect


class TrackObserver:
    def setup(self, players: List[Player], track: Track, item_manager: ItemManager, game_config: GameConfig, track_processor: TrackProcessor):
        self.players: List[Player] = players
        self.track: Track = track
        
        self.item_manager: ItemManager = item_manager
        self.game_config: GameConfig = game_config

        self.track_processor: TrackProcessor = track_processor
        self.checkpoints: List[Checkpoint] = track_processor.checkpoints

        # Delay before an item can hit the player who placed it
        self.item_hit_delay_ms: float = 1000

        # Remember last positions to form movement segments each frame so we can determine line crossings
        self._last_positions: dict[int, Vector2D] = {
            p.id: p.kart.position for p in self.players
        }

        # Remember last placements
        self._last_placements: dict[int, int] = {
            p.id: 1 for p in self.players
        }

    def update(self):
        self._check_players_node_crossing()

        for player in self.players:
            player.current_placement = self._get_player_lap_placement(player)

        current = {p.id: p.current_placement for p in self.players}
        if current != self._last_placements:
            self._last_placements = current

            # for player in self.players:
            #     print(f"Player {player.id} is now in position {player.current_placement}")

        for player in self.players:
            self._check_itembox_collision(player)
            self._check_item_collision(player)


    def _check_players_node_crossing(self):
        """Check if any player has crossed the checkpoint line for their next node."""
        if not self.checkpoints or len(self.checkpoints) < 2:
            return

        for player in self.players:
            old_pos = self._last_positions.get(player.id, player.kart.position)
            new_pos = player.kart.position

            current_checkpoint_id = player.current_checkpoint_index
            next_checkpoint_id = (current_checkpoint_id + 1) % len(self.checkpoints)
            checkpoint = self.checkpoints[next_checkpoint_id]

            # TODO: You can also drive backward over the line, this might need to be fixed later!
            if do_segments_intersect(old_pos, new_pos, checkpoint.line_start, checkpoint.line_end):
                self.track_processor.on_checkpoint_crossed(player, next_checkpoint_id)

            # Store new position for next frame
            self._last_positions[player.id] = new_pos
    

    def _get_player_lap_placement(self, player: Player) -> int:
        """ Determine the player's current placement in the race based on laps and checkpoints """

        # Sort players by laps, then by checkpoint index, then by distance to closest point on the next checkpoint line
        sorted_players = sorted(
            self.players,
            key=lambda p: (
                -p.current_lap,
                -p.current_checkpoint_index,
                self._get_distance_to_closest_point_on_next_checkpoint(p)
            )
        )

        return sorted_players.index(player) + 1
    

    def _get_distance_to_closest_point_on_next_checkpoint(self, player: Player) -> float:
        """ Calculate distance from player's kart to the closest point on the next checkpoint line """
        next_checkpoint_id = (player.current_checkpoint_index + 1) % len(self.checkpoints)
        checkpoint = self.checkpoints[next_checkpoint_id]

        line_start = checkpoint.line_start
        line_end = checkpoint.line_end
        kart_pos = player.kart.position

        # Project kart position onto the line segment
        line_dx = line_end.x - line_start.x
        line_dy = line_end.y - line_start.y
        line_length_sq = line_dx ** 2 + line_dy ** 2

        if line_length_sq == 0:
            return kart_pos.dist(line_start)

        line_progress = ((kart_pos.x - line_start.x) * line_dx + (kart_pos.y - line_start.y) * line_dy) / line_length_sq
        line_progress = max(0, min(1, line_progress))
        projection = Vector2D(line_start.x + line_progress * line_dx, line_start.y + line_progress * line_dy)
        return kart_pos.dist(projection)


    def _check_itembox_collision(self, player: Player):
        """
        Check if the player crossed any itembox between old_pos and new_pos.
        """
        if not self.track.itemboxes:
            return

        pickup_radius = 20.0 #idk wat hier moet
        for box in self.track.itemboxes:
            if not box.is_active:
                continue
             
            if collides(player.kart.position, box.position, pickup_radius):
                self.track_processor.on_itembox_collected(player, box)


    def _check_item_collision(self, player: Player):
        """ Handle player colliding with an item """

        # Check this player against all active items
        
        for item in self.item_manager.active_items:
            if item.position is None or item.collision_radius is None:
                continue
            
            # item must be alive at least some time before the owner can be hit by it
            if item.caster_id == player.id and item.alive_time_in_ms < self.item_hit_delay_ms:
                continue 

            collision_radius = item.collision_radius
            if collides(player.kart.position, item.position, collision_radius):
                self.track_processor.on_item_collision(player, item)
                return
    def get_checkpoint_pos_by_id(self, id: int):
        return self.checkpoints[id].position

