# Resources:
# - https://stackoverflow.com/questions/64396183/opencv-find-a-middle-line-of-a-contour-python 

import numpy as np
from utils.types import Vector2D, Kart
import cv2
from communication.game_server import GameServer

class KartDetector:
    def __init__(self):
        self.last_car_position = None
        self.max_dist = 200
        self._green_lower = np.array([40, 70, 70])
        self._green_upper = np.array([80, 255, 255])

        self.colors = {
            "green": (1, self._green_lower, self._green_upper),
        }

        self._minimum_contour_area = 25 # Beware this might be changed based on viewpoint and kart size
        self._stream = GameServer()

    def detect_karts(self, frame: np.ndarray) -> tuple[np.ndarray, list[Kart]]:
        kart_list: list[Kart] = []

        for color in self.colors:
            id, lower_color, upper_color = self.colors[color]
            color_mask = self._detect_color(frame, upper_color, lower_color)
            center_point = self._detect_biggest_blob(color_mask)
            if self._is_valid_position(center_point):
                kart_list.append(Kart(id=id, playerId=(id+1), position=center_point, rotation=0, color=0x00FF00)) #TODO: Fix color & Rotation
        
        if kart_list:
            karts_frame = self._draw_karts(frame, kart_list)
            return karts_frame, kart_list

        return frame, kart_list
    
    def _detect_color(self, frame: np.ndarray, upper_color: np.ndarray, lower_color: np.ndarray) -> np.ndarray:
        if upper_color.size != 3 or lower_color.size != 3:
            raise ValueError("upper_color and lower_color must be arrays of size 3 (HSV)")

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        color_mask = cv2.inRange(hsv, lower_color, upper_color)
        return color_mask

    def _detect_biggest_blob(self, mask_frame) -> Vector2D:        
        # Morphological filtering
        dilation_kernel = np.ones((3, 3), np.uint8)

        # dilated = cv2.dilate(mask_frame, dilation_kernel, iterations=20)
        # eroded = cv2.erode(dilated, dilation_kernel, iterations=15)

        closing = cv2.morphologyEx(mask_frame, cv2.MORPH_CLOSE, dilation_kernel)

        # Find contours
        contours, _ = cv2.findContours(closing, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filtered_contours = [cnt for cnt in contours if cv2.contourArea(cnt) > self._minimum_contour_area]

        if not filtered_contours:
            return None
        
        largest_contour = max(filtered_contours, key=cv2.contourArea)

        x, y, w, h = cv2.boundingRect(largest_contour)

        # Compute centroid from rectangle
        rect_center_x = x + w // 2
        rect_center_y = y + h // 2

        # Centroid marker

        center_point = Vector2D(rect_center_x, rect_center_y)

        return center_point
    
    def _is_valid_position(self, currentCenterPoint) -> bool:
        if currentCenterPoint is None:
            return False  # can't process without a current point

        if currentCenterPoint is not None and self.last_car_position is not None:
            pixel_dist = np.linalg.norm(currentCenterPoint.to_array() - self.last_car_position.to_array())
            if pixel_dist > self.max_dist:
                is_valid_point = False
                print(f"Skipping frame — movement too large ({pixel_dist:.2f}px)")
            else:
                is_valid_point = True

            self.last_car_position = currentCenterPoint
            return is_valid_point

        # Otherwise, update and accept
        self.last_car_position = currentCenterPoint
        return False
        

    def _draw_karts(self, frame: np.ndarray, karts: list[Kart], size = 25):
        for kart in karts:
            cx, cy = kart.position.x, kart.position.y
            top_left = (cx - size, cy - size)
            bottom_right = (cx + size, cy + size)

            # Draw  square
            cv2.rectangle(frame, top_left, bottom_right, (0, 255, 0), 2)

            # Draw Player above square
            cv2.putText(
                frame,
                f"Player {kart.id}",
                (cx - size, cy - size - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        return frame