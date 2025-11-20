import math
from typing import List
from models.game_objects.checkpoint import Checkpoint
from models.game_objects.player import Player
from models.game_objects.track import Track
from utils.types import Vector2D
from utils.geometry import do_segments_intersect


class TrackObserver:
    def __init__(self, players: List[Player], track: Track):
        self.players = players
        self.track = track
        self.checkpoints = self.track.checkpoints

        # Build checkpoint lines
        self._build_checkpoints()

        # Remember last positions to form movement segments each frame so we can determine line crossings
        self._last_positions: dict[int, Vector2D] = {
            p.id: p.kart.position for p in self.players
        }

        # Remember last placements
        self._last_placements: dict[int, int] = {
            p.id: 1 for p in self.players
        }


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


    def update(self):
        self._check_players_node_crossing()

        for player in self.players:
            player.current_placement = self._get_player_lap_placement(player)

        current = {p.id: p.current_placement for p in self.players}
        if current != self._last_placements:
            self._last_placements = current

            for player in self.players:
                print(f"Player {player.id} is now in position {player.current_placement}")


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
                self._on_player_crossed_checkpoint(player, next_checkpoint_id)

            # Store new position for next frame
            self._last_positions[player.id] = new_pos
    

    def _on_player_crossed_checkpoint(self, player: Player, checkpoint_id: int):
        """ Handle player crossing a checkpoint """
        player.current_checkpoint_index = checkpoint_id
        if checkpoint_id == 0:
            player.current_lap += 1
        print(f"Player {player.id} crossed checkpoint {checkpoint_id}, lap {player.current_lap}")
        
    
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
