import numpy as np
from utils.types import Vector2D, Corner
import cv2
import time
from cv2 import aruco

class CornerDetector:
    def __init__(self, dictionary=aruco.DICT_ARUCO_ORIGINAL):
        self._dictionary = aruco.getPredefinedDictionary(dictionary)
        self._parameters = aruco.DetectorParameters()
        self._detector = aruco.ArucoDetector(self._dictionary, self._parameters)

    def get_circuit_mask(self, frame) -> tuple[np.ndarray, np.ndarray]:
        if frame is None:
            return frame, None

        corners = self._detect_corners(frame)
        if len(corners) != 4:
            return frame, None
    
        mask = self._create_circuit_mask(frame, corners)
        masked_frame = cv2.bitwise_and(frame, frame, mask=mask)
        return masked_frame, mask

    def get_circuit_perspective(self, frame) -> tuple[np.ndarray, np.ndarray]:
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
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        inverted_gray = cv2.bitwise_not(gray_frame)

        marker_corners, marker_ids, rejected_candidates = self._detector.detectMarkers(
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

    def _create_circuit_mask(self, frame: np.ndarray, corners: list[Corner]) -> np.ndarray:
        """"Create a binary mask for the circuit area defined by the corners. No perspective transform."""
        xs = [c.position.x for c in corners]
        ys = [c.position.y for c in corners]
        
        x_min, x_max = int(min(xs)), int(max(xs))
        y_min, y_max = int(min(ys)), int(max(ys))

        mask = np.zeros(frame.shape[:2], dtype=np.uint8)
        mask[y_min:y_max, x_min:x_max] = 255

        return mask

    def detect_aruco_markers(self, controller):
        """Blocking function until aruco markers have been found."""
        while controller.tranform_matrix is None:
            # Perform corner detection
            frame = controller.camera.generate_frame()
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

            if frame is None:
                time.sleep(0.01)
                return

            warped_frame, controller.tranform_matrix = self.get_circuit_perspective(frame)
            controller.server.push_frame(warped_frame)