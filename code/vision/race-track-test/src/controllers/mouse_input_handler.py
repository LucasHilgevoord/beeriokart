import tkinter as tk

from utils.types import Vector2D

class MouseInputHandler:

    def __init__(self):
        self.mouse_pos: Vector2D | None = None
        self.canvas: tk.Canvas | None = None

    def attach_canvas(self, canvas: tk.Canvas):
        """Attach a canvas"""
        self.canvas = canvas
        self.enable_mouse_control()

    def enable_mouse_control(self):
        """ Enable mouse control on the canvas """
        self.canvas.bind("<Motion>", self._on_mouse_move)

    def _on_mouse_move(self, event):
        self.mouse_pos = Vector2D(event.x, event.y)


