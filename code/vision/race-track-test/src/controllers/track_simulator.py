import math
import random
from typing import List
from controllers.item_manager import ItemManager
from helpers.mouse_input_handler import MouseInputHandler
from models.game_objects.player import Player
from models.game_objects.track import Track
from utils.types import Vector2D
from utils.geometry import angle_between

class TrackSimulator:
    mouse_control_enabled = False

    def __init__(self, players: List[Player], track: Track, item_manager: ItemManager, input_handler: MouseInputHandler = None):
        self.players = players
        self.track = track

        self.item_manager = item_manager
        self.input_handler = input_handler

        self.use_chance_for_item_use = 100

        # Create a target position for each player
        self.target_positions: dict[int, Vector2D] = {}

        # Remember last checkpoint index for each player so we can detect when they pass a checkpoint
        self.last_checkpoint_index: dict[int, int] = {}


    def place_players_at_start(self):
        """ Place all players at their starting positions """
        for i, player in enumerate(self.players):
            start_position = self.track.player_start_positions[i % len(self.track.player_start_positions)]
            player.kart.position = start_position.position

            player.current_checkpoint_index = 0
            self.target_positions.pop(player.id, None)
            self.last_checkpoint_index[player.id] = player.current_checkpoint_index


    def update(self, delta_time: float):
        if not self.track.checkpoints:
            return

        for player in self.players:
            if player.kart.is_force_stop:
                continue
            self._move_player_to_next_target(player, delta_time)

        # Use the items right after they get it.
        for player in self.players:
            if len(player.item_inventory) >= 1:
                # Added extra chance to drop an item to make simulation a bit smoother
                random_drop_chance = random.randint(1, self.use_chance_for_item_use)
                if random_drop_chance == 1:
                    self.item_manager.use_item(player, player.item_inventory[0])

    
    def _get_player_target_pos(self, player: Player) -> Vector2D:
        """ Get or create the target position for the player """

        checkpoints = self.track.checkpoints
        current_id_index = player.current_checkpoint_index

        # Detect if observer advanced the checkpoint index
        last_id_index = self.last_checkpoint_index.get(player.id)
        if (last_id_index is None) or (last_id_index != current_id_index):
            # Clear old target, and set new last index
            self.target_positions.pop(player.id, None)
            self.last_checkpoint_index[player.id] = current_id_index

        # If we already have a target for this checkpoint, reuse it
        if player.id in self.target_positions:
            return self.target_positions[player.id]

        # Determine next checkpoint index
        next_id_index = (current_id_index + 1) % len(checkpoints)
        checkpoint = checkpoints[next_id_index]

        posA = checkpoint.line_start
        posB = checkpoint.line_end

        # from current position to line center 
        curr_pos = player.kart.position
        forward = Vector2D(checkpoint.position.x - curr_pos.x, checkpoint.position.y - curr_pos.y)

        # If forward is zero that it is exactly at center, just use line direction as forward
        if forward.x == 0 and forward.y == 0:
            forward = Vector2D(posB.x - posA.x, posB.y - posA.y)

        max_attempts = 10
        target = None

        for _ in range(max_attempts):
            # Pick a random point on the checkpoint line
            t = random.random()
            px = posA.x + (posB.x - posA.x) * t
            py = posA.y + (posB.y - posA.y) * t
            candidate = Vector2D(px, py)

            # Direction from current position to this candidate
            to_candidate = Vector2D(candidate.x - curr_pos.x, candidate.y - curr_pos.y)
            angle = angle_between(forward, to_candidate)

            max_steer_rad = math.radians(player.kart.steer_angle_deg)
            if angle <= max_steer_rad:
                target = candidate
                break
        
        # If we didn't get a valid target, just use the center point
        if target is None:
            target = checkpoints[next_id_index].position

        self.target_positions[player.id] = target
        return target


    def _move_player_to_next_target(self, player: Player, dt: float):
        """ Move the player towards their next node """

        if (self.mouse_control_enabled and player.id == 0):
            # Move the player to the position of the mouse for testing
            mouse_pos = self.input_handler.mouse_pos
            if (mouse_pos is not None):
                player.kart.position = self.input_handler.mouse_pos
            return

        checkpoints = self.track.checkpoints
        if len(checkpoints) < 2:
            return
        
        curr_pos = player.kart.position
        target_pos = self._get_player_target_pos(player)

        # direction from kart to target
        dx = target_pos.x - curr_pos.x
        dy = target_pos.y - curr_pos.y
        dist = math.hypot(dx, dy)

        # Normalize direction
        dirX = dx / dist
        dirY = dy / dist

        # Set movevement distance for this frame
        speed = player.kart.boost_speed if player.kart.is_boosting else player.kart.normal_speed

        max_move = speed * dt
        new_x = curr_pos.x + dirX * max_move
        new_y = curr_pos.y + dirY * max_move
        player.kart.position = Vector2D(new_x, new_y)

        # print(f"Player {player.id} moved to {player.kart.position} towards node {next_id}")