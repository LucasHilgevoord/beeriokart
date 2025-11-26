from typing import List
from controllers.item_manager import ItemManager
from models.game_objects.checkpoint import Checkpoint
from models.game_objects.item import Item
from models.game_objects.player import Player
from models.game_objects.track import Track
from utils.svg_render import svg_to_png
import tkinter as tk

class TrackVisualizer:
    def __init__(self, app, svg_path, canvas_width, canvas_height, track: Track, item_manager: ItemManager):
        self.master = app
        app.title("Track Visualizer")

        self.track = track
        self.item_manager = item_manager

        # Setup canvas to display the track
        self.canvas = tk.Canvas(app, width=canvas_width, height=canvas_height)
        self.canvas.pack()

        # Convert SVG to png and load it
        track_image_data = svg_to_png(svg_path, canvas_width, canvas_height)
        self.track_image = tk.PhotoImage(data=track_image_data)

        # Draw it as background
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.track_image)

        # Dictionary to hold player ui elements
        self.player_ui: dict[int, dict[str, int]] = {}

        # Draw track nodes
        self._draw_checkpoints()

        # Draw player spawn points
        self._draw_spawn_points()

        # Draw itemboxes
        self.itembox_ui: dict[int, dict[str, int]] = {}
        self.draw_itemboxes()

        # Active items UI
        self.active_items_ui: dict[int, dict[str, int]] = {}

    def _draw_checkpoints(self):
        """ Method to draw track nodes on the canvas """
        # Draw the track nodes on the canvas
        if (not self.track.checkpoints):
            print("Warning: No track checkpoints found!")
            return
        
        radius = 5
        for checkpoint in self.track.checkpoints:
            checkpoint: Checkpoint
            # Make the node 0 blue, others red
            color = "blue" if checkpoint.id == 0 else "#ffd9d9"

            pos = checkpoint.position
            x, y = pos.x, pos.y
            self.canvas.create_oval(x - radius, y - radius, x + radius, y + radius, fill=color, outline="white", tags="node_marker")
            self.canvas.create_line(checkpoint.line_start.x, checkpoint.line_start.y, checkpoint.line_end.x, checkpoint.line_end.y, fill="#ffd9d9", width=2)

        # Draw a line connecting the nodes
        for i in range(len(self.track.checkpoints)):
            start_node = self.track.checkpoints[i]
            end_node = self.track.checkpoints[(i + 1) % len(self.track.checkpoints)]
            self.canvas.create_line(start_node.position.x, start_node.position.y,end_node.position.x, end_node.position.y,fill="orange", width=2, dash=(4, 2))

        self.canvas.tag_raise("node_marker")

    def _draw_spawn_points(self):
        """ Method to draw player spawn points on the canvas """
        if (not self.track.player_start_positions):
            print("Warning: No player start positions found!")
            return
        
        height = 15
        width = 25
        for start_pos in self.track.player_start_positions:
            pos = start_pos.position
            x, y = pos.x, pos.y
            self.canvas.create_rectangle(x - width, y - height, x + width, y + height, outline="gray", width=2)

    def draw_players(self, players: List[Player]):
        """ Draw player karts on the canvas """
        if (not players):
            print("Warning: No players found!")
            return
        
        colors = ["green", "blue", "red", "yellow", "purple", "orange", "black"]
        
        radius = 8
        for player in players:
            pos = player.kart.position
            x, y = pos.x, pos.y
            player_kart_id = self.canvas.create_oval(x - radius, y - radius, x + radius, y + radius, fill=colors[player.id], outline="white")

            # Store UI elements for later updates
            id_text_id = self.canvas.create_text(
                pos.x, pos.y - 15,
                text=f"ID: {player.id}",
                fill="black",
                font=("Arial", 10, "bold")
            )

            # Draw the lap number above the kart
            lap_text_id = self.canvas.create_text(
                pos.x, pos.y - 30,
                text=f"Lap: {player.current_lap}",
                fill="black",
                font=("Arial", 10, "bold")
            )

            # Draw the placement in the race
            pos_text_id = self.canvas.create_text(
                pos.x, pos.y - 45,
                text=f"Place: {player.current_placement}",
                fill="black",
                font=("Arial", 10, "bold")
            )

            # Store all UI elements in a dictionary so we can update them later
            self.player_ui[player.id] = {
                "kart": player_kart_id,
                "id_text": id_text_id,
                "lap_text": lap_text_id,
                "pos_text": pos_text_id,
            }


    def draw_itemboxes(self):
        if (not self.track.itemboxes):
            return
        
        self.box_size = 10
        for box in self.track.itemboxes:
            pos = box.position
            x, y = pos.x, pos.y
            s = self.box_size
            rect = self.canvas.create_rectangle(x - s, y - s, x + s, y + s, fill="cyan", outline="blue", width=2)
            self.itembox_ui[box.id] = {
                "rect": rect,
                "size": s,
                "dir": 1
            }

            if not box.is_active:
                self.canvas.itemconfigure(rect, state=tk.HIDDEN)

        self._animate_itemboxes()
    
    
    def _update_itemboxes(self):
        """Show/hide item boxes"""
        for box in self.track.itemboxes:
            ui = self.itembox_ui.get(box.id)
            if ui is None:
                continue

            rect_id = ui["rect"]
            if box.is_active:
                self.canvas.itemconfigure(rect_id, state=tk.NORMAL)
            else:
                self.canvas.itemconfigure(rect_id, state=tk.HIDDEN)


    def _animate_itemboxes(self):
        """Animate itemboxes to pulse (grow/shrink)."""

        for box_id, ui in self.itembox_ui.items():
            if not self.track.itemboxes[box_id].is_active:
                continue

            rect_id = ui["rect"]
            size = ui["size"]
            direction = ui["dir"]

            # Grow/shrink speed
            size += direction * 0.3

            # Clamp limits
            max_size = self.box_size + 2
            min_size = self.box_size
            if size > max_size:
                direction = -1
            elif size < min_size:
                direction = 1

            # Store updated values
            ui["size"] = size
            ui["dir"] = direction

            # Get center
            x1, y1, x2, y2 = self.canvas.coords(rect_id)
            cx = (x1 + x2) / 2
            cy = (y1 + y2) / 2

            # Update box size
            self.canvas.coords(
                rect_id,
                cx - size, cy - size,
                cx + size, cy + size
            )

        self.master.after(40, self._animate_itemboxes)


    def _update_players(self, players: List[Player]):
        """ Update player kart positions on the canvas """
        if not players:
            print("Warning: No players found!")
            return

        radius = 8
        for player in players:
            ui = self.player_ui.get(player.id)
            if ui is None:
                continue

            pos = player.kart.position
            x, y = pos.x, pos.y

            # Update kart
            self.canvas.coords(
                ui["kart"],
                x - radius, y - radius, x + radius, y + radius
            )

            # Update ID text
            self.canvas.coords(ui["id_text"], x, y - 15)

            # Update lap text
            self.canvas.coords(ui["lap_text"], x, y - 30)
            self.canvas.itemconfig(ui["lap_text"], text=f"Lap: {player.current_lap}")

            # Update position text
            self.canvas.coords(ui["pos_text"], x, y - 45)
            self.canvas.itemconfig(
                ui["pos_text"],
                text=f"Place: {player.current_placement}"
            )

    def _get_active_item_keys(self) -> set[tuple[int, int]]:
        """Build a set for all currently active items."""

        return {
            (item.caster_id, id(item))
            for item in self.item_manager.active_items
                if item.position is not None and item.collision_radius is not None
        }


    def _cleanup_inactive_item_ui(self, active_keys: set[tuple[int, int]]):
        """Remove UI elements whose items are no longer active."""
        for ui_key in list(self.active_items_ui.keys()):
            if ui_key not in active_keys:
                ui = self.active_items_ui.pop(ui_key)
                self.canvas.delete(ui["item"])


    def _create_or_update_item_ui(self, item: Item) -> int | None:
        if (
            item.ui_id is None or
            item.position is None or
            item.collision_radius is None
        ):
            return None

        ui_key = item.ui_id
        ui = self.active_items_ui.get(ui_key)
        radius = item.collision_radius + 1
        color = item.color or "red"

        x, y = item.position.x, item.position.y

        if ui is None:
            # Create new UI element
            item_id = self.canvas.create_oval(
                x - radius, y - radius, x + radius, y + radius,
                fill=color, outline="black"
            )
            self.active_items_ui[ui_key] = {"item": item_id}

        else:
            # Update existing UI element
            item_id = ui["item"]
            self.canvas.coords(
                item_id,
                x - radius, y - radius, x + radius, y + radius
            )

        return ui_key



    def _update_active_items(self):
        seen = set()
        for item in self.item_manager.active_items:
            key = self._create_or_update_item_ui(item)
            if key is not None:
                seen.add(key)

        # Remove UI elements no longer active
        for ui_key in list(self.active_items_ui.keys()):
            if ui_key not in seen:
                self.canvas.delete(self.active_items_ui[ui_key]["item"])
                del self.active_items_ui[ui_key]


    def update(self, players: List[Player]):
        self._update_players(players)
        self._update_itemboxes()
        self._update_active_items()