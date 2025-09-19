# Resources:
# - https://stackoverflow.com/questions/64396183/opencv-find-a-middle-line-of-a-contour-python 

import numpy as np
from utils.types import Vector2D, TrackedKart
from controllers.video_streaming import VideoStreaming
import cv2
import time

class KartDetector:
    def __init__(self):
        self.__stream = VideoStreaming()

        self.green_lower = np.array([40, 70, 70])
        self.green_upper = np.array([80, 255, 255])

        self.colors = {
            "green": (1, self.green_lower, self.green_upper),
        }

        self.minimum_contour_area = 5000 # Beware this might be changed based on viewpoint and kart size

    def detect_karts(self, frame: np.ndarray) -> list[TrackedKart]:
        kart_list: list[TrackedKart] = []

        for color in self.colors:
            id, lower_color, upper_color = self.colors[color]
            color_mask = self.detect_color(frame, upper_color, lower_color)
            blob_frame, center_point = self.detect_biggest_blob(color_mask)
            self.__stream.push_frame(blob_frame)
            if center_point is not None:
                kart_list.append(TrackedKart(id=id, position=center_point))
        
        return kart_list
    
    def detect_color(self, frame: np.ndarray, upper_color: np.ndarray, lower_color: np.ndarray) -> np.ndarray:
        if upper_color.size != 3 or lower_color.size != 3:
            raise ValueError("upper_color and lower_color must be arrays of size 3 (HSV)")

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        color_mask = cv2.inRange(hsv, lower_color, upper_color)
        return color_mask

    def detect_biggest_blob(self, mask_frame) -> tuple[np.ndarray, Vector2D]:
        edges = cv2.Canny(mask_frame, 30, 100)  # Lower thresholds for more edges
        
        dilation_kernel = np.ones((3, 3), np.uint8)
        dilated = cv2.dilate(edges, dilation_kernel, iterations=2)

        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filtered_contours = [cnt for cnt in contours if cv2.contourArea(cnt) > self.minimum_contour_area]
        
        if not filtered_contours:
            return np.zeros_like(mask_frame), None
        
        # Create an empty image to draw contours on
        filtered_contour_image = np.zeros_like(mask_frame)
        largest_contour = max(filtered_contours, key=cv2.contourArea)
        cv2.drawContours(filtered_contour_image, [largest_contour], -1, (255, 255, 255), thickness=5) # cv2.FILLED to fill completely 

        # Compute centroid of the largest contour
        center_point: Vector2D = None
        centroid = cv2.moments(largest_contour)
        if centroid['m00'] != 0:
            center_point = Vector2D(
                x=int(centroid['m10'] / centroid['m00']),
                y=int(centroid['m01'] / centroid['m00'])
            )
            cv2.circle(filtered_contour_image, (center_point.x, center_point.y), radius=10, color=(127, 127, 127), thickness=-1)

        return filtered_contour_image, center_point