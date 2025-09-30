# Resources:
# - https://stackoverflow.com/questions/64396183/opencv-find-a-middle-line-of-a-contour-python 

import numpy as np
from utils.types import Vector2D, TrackedKart
from controllers.video_streaming import VideoStreaming
import cv2

class KartDetector:
    def __init__(self):
        self._stream = VideoStreaming()

        self._green_lower = np.array([40, 70, 70])
        self._green_upper = np.array([80, 255, 255])

        self.colors = {
            "green": (1, self._green_lower, self._green_upper),
        }

        self._minimum_contour_area = 5000 # Beware this might be changed based on viewpoint and kart size

    def detect_karts(self, frame: np.ndarray) -> tuple[np.ndarray, list[TrackedKart]]:
        kart_list: list[TrackedKart] = []

        for color in self.colors:
            id, lower_color, upper_color = self.colors[color]
            color_mask = self._detect_color(frame, upper_color, lower_color)
            center_point = self._detect_biggest_blob(color_mask)
            if center_point is not None:
                kart_list.append(TrackedKart(id=id, position=center_point))
        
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
        #TODO: Test if finding countours directly is better than canny + dilation
        edges = cv2.Canny(mask_frame, 30, 100)  # Lower thresholds for more edges
        
        #TODO: Test if dilation is required (expensive operation)
        dilation_kernel = np.ones((3, 3), np.uint8)
        dilated = cv2.dilate(edges, dilation_kernel, iterations=2)

        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filtered_contours = [cnt for cnt in contours if cv2.contourArea(cnt) > self._minimum_contour_area]
        
        if not filtered_contours:
            return None
        largest_contour = max(filtered_contours, key=cv2.contourArea)
        
        # Compute centroid of the largest contour
        center_point: Vector2D = None
        centroid = cv2.moments(largest_contour)
        if centroid['m00'] != 0:
            center_point = Vector2D(
                x=int(centroid['m10'] / centroid['m00']),
                y=int(centroid['m01'] / centroid['m00'])
            )
        
        return center_point
    

    def _draw_karts(self, frame: np.ndarray, karts: list[TrackedKart], size = 50):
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