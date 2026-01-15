# boundary_detector.py
# Author: Melvin Moes
# Description: Detects track boundaries from SVG maps and checks kart positions against them.

import os
import cv2
import numpy as np
import cairosvg
from utils.types import Vector2D

class BoundaryDetector:
    def __init__(self, svg_folder: str):
        self.svg_folder = svg_folder
        self.boundary_mask = None

    def detect_boundaries(self, map_svg: str, resolution: tuple[int, int] = (1920, 1080)) -> bool:
        """
        Loads an SVG map file, rasterizes it to the specified resolution, and generates
        a binary boundary mask used to determine whether karts are inside or outside
        the playable track area.

        Args:
            map_svg (str): The filename of the SVG map to load (e.g., "track1.svg").

            resolution (tuple[int, int], optional): The target raster resolution as (width, height). This should match the
                                                    resolution of the camera or gameplay frame. Defaults to (1920, 1080).

        Returns:
            bool: True if boundaries were successfully detected.
        """
        svg_path = os.path.join(self.svg_folder, map_svg)
        if not os.path.exists(svg_path):
            print(f"[BoundaryDetector] SVG not found for map={map_svg}")
            return False
        
        # Rasterize SVG to PNG at resolution of frame resolution
        width, height = resolution
        png_data = cairosvg.svg2png(url=svg_path, output_width=width, output_height=height)
        png = np.frombuffer(png_data, np.uint8)
        raster = cv2.imdecode(png, cv2.IMREAD_GRAYSCALE)
        contours, _ = cv2.findContours(raster, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

        if not contours:
            print(f"[BoundaryDetector] No contours found for map_id={map_svg}")
            return False

        print(f"Contours detected: {len(contours)}")

        # Sort contours by area
        contours = sorted(contours, key=cv2.contourArea, reverse=True)

        # Create mask
        mask = np.zeros_like(raster)
        cv2.drawContours(mask, [contours[0]], -1, 255, thickness=cv2.FILLED)
        if len(contours) > 1:
            cv2.drawContours(mask, [contours[-1]], -1, 0, thickness=cv2.FILLED)

        self.boundary_mask = mask
        if self.boundary_mask is None:
            print(f"[BoundaryDetector] Failed to decode rasterized PNG for map_id={map_svg}")
            return False
        
        return True
    
    def draw_boundaries(self, frame: np.ndarray) -> np.ndarray:
        """
        Overlays the boundary mask onto the given frame (for visualization).

        Args:
            frame (np.ndarray): The input frame onto which the boundaries will be drawn.

        Returns:
            np.ndarray: The frame with boundaries overlaid.
        """
        if self.boundary_mask is None:
            print("[BoundaryDetector] Boundary mask not initialized. Call detectBoundaries() first.")
            return frame

        if frame.shape[:2] != self.boundary_mask.shape[:2]:
            print(f"[BoundaryDetector] Frame size does not match boundary mask size. Frame: {frame.shape[:2]}, Mask: {self.boundary_mask.shape[:2]}")
            return frame
        
        # Create color overlay
        overlay = cv2.cvtColor(self.boundary_mask, cv2.COLOR_GRAY2BGR)
        color_mask = np.zeros_like(overlay)
        color_mask[:, :, 1] = overlay[:, :, 0]  # green channel

        blended = cv2.addWeighted(frame, 0.8, color_mask, 0.3, 0)
        return blended
    
    def is_kart_out_of_bounds(self, kart_position: Vector2D) -> bool:
        """
        Check if the kart is out of bounds based on its position compared to the boundary. 
        Boundary is detected by first calling detectBoundaries

        0 = Black pixel (out of bounds)

        Args:
            kart_position (Vector2D): The (x, y) position of the kart in pixel coordinates.

        Returns:
            bool: True if the kart is out of bounds, False otherwise.
        """
        if self.boundary_mask is None:
            raise ValueError("Boundary mask not initialized. Call detectBoundaries() first.")
        
        # Convert to integer pixel indices
        x = int(kart_position.x)
        y = int(kart_position.y)
        h, w = self.boundary_mask.shape[:2]

        # If it's outside the rendered area, just treat as out of bounds
        if x < 0 or y < 0 or x >= w or y >= h:
            return True

        return bool(self.boundary_mask[y, x] == 0)  