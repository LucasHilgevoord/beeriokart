# Resources:
# - https://stackoverflow.com/questions/64396183/opencv-find-a-middle-line-of-a-contour-python 

import numpy as np
from utils.types import Vector2D
import cv2
from models.game_objects.kart import Kart
from communication.game_server import GameServer

class KartDetector:
    def __init__(self):
        self.kf = cv2.KalmanFilter(4, 2)
        dt = 1.0
        self.kf.transitionMatrix = np.array([
            [1, 0, dt, 0],
            [0, 1, 0, dt],
            [0, 0, 1, 0 ],
            [0, 0, 0, 1 ],
        ], dtype=np.float32)
        self.kf.measurementMatrix = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0]
        ], dtype=np.float32)
        self.kf.processNoiseCov = np.eye(4, dtype=np.float32) * 1e-2
        self.kf.measurementNoiseCov = np.eye(2, dtype=np.float32) * 1e-1
        self.kf.errorCovPost = np.eye(4, dtype=np.float32)
        self.initialized = False


        self.last_car_position = None
        self.max_dist = 500
        self._green_lower = np.array([40, 70, 50])
        self._green_upper = np.array([80, 255, 255])

        self.colors = {
            "green": (1, self._green_lower, self._green_upper),
        }

        self._minimum_contour_area = 25
        self._stream = GameServer()

    def _kalman_update(self, center_point: Vector2D | None) -> Vector2D | None:
        # First frame: initialize KF
        if not self.initialized:
            if center_point is None:
                return None

            self.kf.statePost = np.array(
                [center_point.x, center_point.y, 0, 0],
                dtype=np.float32
            ).reshape(4,1)
            self.initialized = True
            return center_point

        # Always predict first
        pred = self.kf.predict()
        pred_point = Vector2D(int(pred[0]), int(pred[1]))

        # If no point exists return the prediction
        if center_point is not None:
            z = np.array([center_point.x, center_point.y], dtype=np.float32).reshape(2,1)
            est = self.kf.correct(z)
            return Vector2D(int(est[0]), int(est[1]))

        return pred_point

    def detect_karts(self, frame: np.ndarray, debug_mode = False) -> tuple[np.ndarray, list[Kart]]:
        kart_list: list[Kart] = []

        for color in self.colors:
            id, lower_color, upper_color = self.colors[color]
            color_mask = self._detect_color(frame, upper_color, lower_color)
            center_point = self._detect_biggest_blob(color_mask)
            filtered_position = self._kalman_update(center_point)

            if self._is_valid_position(filtered_position):
                kart_list.append(Kart(id=id, position=filtered_position))
        
        if debug_mode:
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
        closing = cv2.morphologyEx(mask_frame, cv2.MORPH_CLOSE, dilation_kernel)

        # Find contours
        contours, _ = cv2.findContours(closing, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        filtered_contours = [cnt for cnt in contours if cv2.contourArea(cnt) > self._minimum_contour_area]

        if not filtered_contours:
            return None
        
        largest_contour = max(filtered_contours, key=cv2.contourArea)

        x, y, w, h = cv2.boundingRect(largest_contour)

        # Compute center from rectangle
        rect_center_x = x + w // 2
        rect_center_y = y + h // 2
        center_point = Vector2D(rect_center_x, rect_center_y)

        return center_point
    
    def _is_valid_position(self, currentCenterPoint) -> bool:
        if currentCenterPoint is None:
            return False

        if currentCenterPoint is not None and self.last_car_position is not None:
            pixel_dist = np.linalg.norm(
                currentCenterPoint.to_array() - self.last_car_position.to_array()
            )
            if pixel_dist > self.max_dist:
                is_valid_point = False
                print(f"Skipping frame — movement too large ({pixel_dist:.2f}px)")
            else:
                is_valid_point = True

            self.last_car_position = currentCenterPoint
            return is_valid_point

        self.last_car_position = currentCenterPoint
        return False
        
    def _draw_karts(self, frame: np.ndarray, karts: list[Kart], size = 25):
        for kart in karts:
            cx, cy = kart.position.x, kart.position.y
            top_left = (cx - size, cy - size)
            bottom_right = (cx + size, cy + size)

            cv2.rectangle(frame, top_left, bottom_right, (0, 255, 0), 2)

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
