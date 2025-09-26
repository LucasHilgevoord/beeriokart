import numpy as np
from utils.types import Vector2D, Corner
from controllers.video_streaming import VideoStreaming
import cv2
from cv2 import aruco

class CornerDetector:
    def __init__(self, dictionary=aruco.DICT_ARUCO_ORIGINAL):
        self._stream = VideoStreaming()
        self._dictionary = aruco.getPredefinedDictionary(dictionary)
        self._parameters = aruco.DetectorParameters_create()
        self._mask = None

    def get_circuit_frame(self, frame) -> np.ndarray:
        if frame is None:
            return frame

        if self._mask is not None:
            return cv2.bitwise_and(frame, frame, mask=self._mask)


        corner_frame, corners = self._detect_corners(frame)

        if len(corners) != 4:
            print(len(corners))
            return frame
        
        print(len(corners))

        self._mask = self._create_circuit_mask(frame, corners)
        return cv2.bitwise_and(frame, frame, mask=self._mask)


    def _detect_corners(self, frame: np.ndarray) -> tuple[np.ndarray, list[Corner]]:
        gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        marker_corners, marker_ids, rejected_candidates = aruco.detectMarkers(
            gray_frame,
            self._dictionary,
            parameters=self._parameters
        )

        corners_list = []
        seen_ids = set()

        if marker_ids is not None and len(marker_ids) > 0:
            cv2.aruco.drawDetectedMarkers(frame, marker_corners, marker_ids)
            print(len(marker_corners))
            for i, marker in enumerate(marker_corners):
                marker_id = int(marker_ids[i, 0])
                
                if marker_id in seen_ids:
                    continue
                seen_ids.add(marker_id)

                # marker has 4 corners, compute the center
                pts = marker.reshape((4, 2))
                center_x = float(np.mean(pts[:, 0]))
                center_y = float(np.mean(pts[:, 1]))

                corners_list.append(
                    Corner(
                        id=marker_id,
                        position=Vector2D(x=center_x, y=center_y)
                    )
                )

        return frame, corners_list

    def _create_circuit_mask(self, frame: np.ndarray, corners: list[Corner]) -> np.ndarray:
        if len(corners) != 4:
            return None

        xs = [c.position.x for c in corners]
        ys = [c.position.y for c in corners]
        
        x_min, x_max = int(min(xs)), int(max(xs))
        y_min, y_max = int(min(ys)), int(max(ys))

        # Create mask
        mask = np.zeros(frame.shape[:2], dtype=np.uint8)
        mask[y_min:y_max, x_min:x_max] = 255

        return mask