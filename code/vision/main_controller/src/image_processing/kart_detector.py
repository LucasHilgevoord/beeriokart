# kart_detector.py
# Author: Melvin Moes
# Description: Detects karts in video frames based on color segmentation and tracks their positions using Kalman filters.
# Resources:
# - https://stackoverflow.com/questions/64396183/opencv-find-a-middle-line-of-a-contour-python 

from typing import List
import numpy as np
from utils.types import ColorRange, Vector2D
import cv2
from models.game_objects.kart import Kart
from communication.game_server import GameServer
class KartDetector:
    def __init__(self, player_count: int, color_ranges: List[ColorRange] = None, max_dist: int = 500, minimum_contour_area: int = 25):
        """
        Initializes the KartDetector with specified color ranges for kart detection.
        Args:
            player_count (int): The number of players/karts to detect.
            color_ranges (List[ColorRange]): List of ColorRange objects defining HSV color ranges for each kart.
            max_dist (int): (Default: 500) Maximum allowed distance (in pixels) a kart can move between frames. 
            minimum_contour_area (int): (Default: 25) Minimum area (in pixels) for detected contours to be considered valid karts.
        """
    
        if color_ranges is None or len(color_ranges) == 0:
            raise ValueError("color_ranges must be provided for KartDetector initialization")
        print("PLAYER COUNT: ", player_count)
        self.player_count = 1
        self.color_ranges = color_ranges[:player_count]

        print(self.color_ranges)
        self.kalman_filters: dict[int, cv2.KalmanFilter] = {}
        self.last_positions: dict[int, Vector2D] = {}

        self.max_dist = max_dist
        self._minimum_contour_area = minimum_contour_area
        self._stream = GameServer()
        
        self.last_car_position = None
    
    # Detection Methods
    def detect_karts(self, frame: np.ndarray, debug_mode = False) -> tuple[np.ndarray, list[Kart]]:
        """
        Detects karts in the given frame based on predefined color ranges.
        Applies color segmentation, blob detection, and Kalman filtering to track kart positions.

        Args:
            frame (np.ndarray): The input video frame in which to detect karts.
            debug_mode (bool): If True, returns a frame with detected karts drawn for debugging purposes.
        Returns:
            tuple[np.ndarray, list[Kart]]: A tuple containing the processed frame (with karts drawn if debug_mode is True)
                                            and a list of detected Kart objects with their positions.
        """

        kart_list: list[Kart] = []

        for color_range in self.color_ranges:
            mask = self._detect_color(frame, np.array(color_range.upper), np.array(color_range.lower))
            
            # To see individual color masks for debugging
            # if color_range.player_id is 0: 
            #     self._stream.push_frame(mask)
                
            center_point = self._detect_biggest_blob(mask)
            filtered = self._kalman_update(center_point, color_range.player_id)

            if self._is_valid_position(filtered, color_range.player_id):
                kart_list.append(Kart(id=color_range.player_id, position=filtered))
        
        if debug_mode:
            if kart_list:
                karts_frame = self._draw_karts(frame, kart_list)
                return karts_frame, kart_list

        return frame, kart_list
    
    def _detect_color(self, frame: np.ndarray, upper_color: np.ndarray, lower_color: np.ndarray) -> np.ndarray:
        """
        Detects pixels within the specified HSV color range.

        Args:
            frame (np.ndarray): The input BGR frame.
            upper_color (np.ndarray): The upper bound of the HSV color range.
            lower_color (np.ndarray): The lower bound of the HSV color range.
        Returns:
            np.ndarray: A binary mask where pixels within the color range are white.
        """
        if upper_color.size != 3 or lower_color.size != 3:
            raise ValueError("upper_color and lower_color must be arrays of size 3 (HSV)")
        
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        color_mask = cv2.inRange(hsv, lower_color, upper_color)
        return color_mask

    def _detect_biggest_blob(self, mask_frame: np.ndarray) -> Vector2D:
        """
        Detects the largest blob in the binary mask and returns its center point.
        Args:
            mask_frame (np.ndarray): The binary mask frame containing blobs.
        Returns:
            Vector2D: The center point of the largest blob, or None if no valid blob is found.
        """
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

    def _draw_karts(self, frame: np.ndarray, karts: list[Kart], size = 25) -> np.ndarray:
        """
        Draws rectangles and player IDs around detected karts on the frame.
        Args:
            frame (np.ndarray): The input video frame.
            karts (list[Kart]): List of detected Kart objects.
            size (int): Half the size of the rectangle to draw around each kart.
        Returns:
            np.ndarray: The frame with detected karts drawn.
        """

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


    # Filtering Methods
    def _create_kalman(self) -> cv2.KalmanFilter:
        """
        Creates and configures a Kalman filter for tracking kart positions.
        Returns:
            cv2.KalmanFilter: The configured Kalman filter instance.
        """
        kf = cv2.KalmanFilter(4, 2)
        dt = 1.0
        kf.transitionMatrix = np.array([
            [1, 0, dt, 0],
            [0, 1, 0, dt],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ], dtype=np.float32)

        kf.measurementMatrix = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0]
        ], dtype=np.float32)

        kf.processNoiseCov = np.eye(4, dtype=np.float32) * 1e-2
        kf.measurementNoiseCov = np.eye(2, dtype=np.float32) * 1e-1
        kf.errorCovPost = np.eye(4, dtype=np.float32)

        return kf

    def _kalman_update(self, measurement: Vector2D | None, player_id: int) -> Vector2D | None:
        """
        Updates the Kalman filter for the given player ID with the new measurement.

        Args:
            measurement (Vector2D | None): The new position measurement, or None if no measurement is available.
            player_id (int): The ID of the player whose Kalman filter to update.
        Returns:
            Vector2D | None: The filtered position estimate, or None if no filter exists and no measurement is provided.
        """
        # Create filter if not existing yet
        if player_id not in self.kalman_filters:
            if measurement is None:
                return None
            kf = self._create_kalman()
            kf.statePost = np.array([measurement.x, measurement.y, 0, 0], dtype=np.float32).reshape(4,1)
            self.kalman_filters[player_id] = kf
            self.last_positions[player_id] = measurement
            return measurement

        # Always predict first
        kf = self.kalman_filters[player_id]
        pred = kf.predict()
        pred_point = Vector2D(int(pred[0]), int(pred[1]))

        # If no point exists return the prediction
        if measurement is not None:
            z = np.array([measurement.x, measurement.y], dtype=np.float32).reshape(2,1)
            est = kf.correct(z)
            point = Vector2D(int(est[0]), int(est[1]))
        else:
            point = pred_point

        return point

    def _is_valid_position(self, point: Vector2D, player_id: int) -> bool:
        """
        Checks if the new position is valid based on the maximum allowed distance from the last position.
        Args:
            point (Vector2D): The new position to validate.
            player_id (int): The ID of the player whose position is being validated.
        Returns:
            bool: True if the position is valid, False otherwise.
        """
        if point is None:
            return False

        last: Vector2D = self.last_positions.get(player_id)
        if last is not None:
            pixel_dist = last.dist(point)
            if pixel_dist > self.max_dist:
                is_valid_point = False
                print(f"Skipping frame — movement too large ({pixel_dist:.2f}px)")
            else:
                is_valid_point = True

            self.last_positions[player_id] = point
            return is_valid_point

        self.last_positions[player_id] = point
        return False