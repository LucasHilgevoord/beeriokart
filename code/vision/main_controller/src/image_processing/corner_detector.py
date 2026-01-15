# corner_detector.py
# Author: Melvin Moes
# Description: Detecting Aruco markers representing circuit corners in images and providing the calculated perspective transforms.
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from controllers.game_controller import GameController

import numpy as np
from utils.types import Vector2D, Corner
import cv2
import time
from cv2 import aruco

class CornerDetector:
    def __init__(self, dictionary=aruco.DICT_ARUCO_ORIGINAL):
        """
        Initialize the CornerDetector with a specified Aruco dictionary.
        Args:
            dictionary: The Aruco dictionary to use for marker detection.
        """
        self._dictionary = aruco.getPredefinedDictionary(dictionary)
        self._parameters = aruco.DetectorParameters()
        self._detector = aruco.ArucoDetector(self._dictionary, self._parameters)
        self._corner_count = 4  # Expecting 4 corners with IDs 0 to 3

    def detect_aruco_markers(self, controller: "GameController"):
        """
        Blocking function until aruco markers have been found.
        Will set the controller's transform matrix once found.
        Args:
            controller: The game controller instance.
        """
        while controller.tranform_matrix is None:
            frame = controller.camera.generate_frame()
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

            if frame is None:
                time.sleep(0.01)
                return

            warped_frame, controller.tranform_matrix = self._get_circuit_perspective(frame)
            controller.server.push_frame(warped_frame)


    def _get_circuit_perspective(self, frame: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """
        Get the perspective transformed frame of the circuit area defined by the detected corners.
        Args:
            frame: The input image frame.
        Returns:
            A tuple containing the warped frame and the perspective transform matrix.
        """
        if frame is None:
            return None, None

        corners = self._detect_corners(frame)
        if len(corners) != 4:
            return frame, None

        # Order corners by ID
        points = np.zeros((4, 2), dtype=np.float32)
        for c in corners:
            points[c.id] = [c.position.x, c.position.y]

        height, width = frame.shape[:2]

        # Create perspective transform matrix
        dst_points = np.array([
            [0, 0],
            [width - 1, 0],
            [width - 1, height - 1],
            [0, height - 1]
        ], dtype=np.float32)
        matrix = cv2.getPerspectiveTransform(points, dst_points)

        warped_frame = cv2.warpPerspective(frame, matrix, (width, height))
        return warped_frame, matrix

    def _detect_corners(self, frame: np.ndarray) -> list[Corner]:
        """
        Detect Aruco markers in the frame and return their corners.
        Args:
            frame: The input image frame.
        Returns:
            A list of detected corners as Corner objects.
        """

        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        inverted_gray = cv2.bitwise_not(gray_frame)

        marker_corners, marker_ids, _ = self._detector.detectMarkers(
            inverted_gray
        )

        corners_list = []
        seen_ids = set()

        if marker_ids is not None and len(marker_ids) > 0:
            for i, marker in enumerate(marker_corners):
                marker_id = int(marker_ids[i, 0])
                
                if marker_id in seen_ids or marker_id > 3:
                    continue
                seen_ids.add(marker_id)

                pts = marker.reshape((4, 2))
                x, y = pts[marker_id]
                
                corners_list.append(
                    Corner(
                        id=marker_id,
                        position=Vector2D(x=int(x), y=int(y))
                    )
                )

        return corners_list
    
    #region Deprecated Methods

    def get_circuit_mask(self, frame: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """
        Gets a masked version of the frame showing only the circuit area.
        Args:
            frame: The input image frame.
        Returns:
            A tuple containing the masked frame and the mask itself.
        Deprecated: Use get_circuit_perspective instead.
        """
        if frame is None:
            return frame, None

        corners = self._detect_corners(frame)
        if len(corners) != self._corner_count:
            return frame, None
    
        mask = self._create_circuit_mask(frame, corners)
        masked_frame = cv2.bitwise_and(frame, frame, mask=mask)
        return masked_frame, mask
    
    def _create_circuit_mask(self, frame: np.ndarray, corners: list[Corner]) -> np.ndarray:
        """
        Create a binary mask for the circuit area defined by the corners. No perspective transform.
        Args:
            frame: The input image frame.
            corners: List of detected corners.
        Returns:
            A binary mask where the circuit area is white and the rest is black.
        Deprecated: Is only used by deprecated method get_circuit_mask.
        """
        xs = [c.position.x for c in corners]
        ys = [c.position.y for c in corners]
        
        x_min, x_max = int(min(xs)), int(max(xs))
        y_min, y_max = int(min(ys)), int(max(ys))

        mask = np.zeros(frame.shape[:2], dtype=np.uint8)
        mask[y_min:y_max, x_min:x_max] = 255

        return mask

    #endregion