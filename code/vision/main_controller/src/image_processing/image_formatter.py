# image_formatter.py
# Author: Melvin Moes
# Description: This ImageFormatter class provides some functionalities to format images.

import cv2
import numpy as np
class ImageFormatter:
    @staticmethod
    def format_perspective_circuit_image(frame: np.ndarray, matrix: np.ndarray, convert_code: int = cv2.COLOR_RGBA2BGR) -> np.ndarray:
        """
        Format the perspective of the circuit image and convert its color space.
        Args:
            frame (np.ndarray): The input image frame.
            matrix (np.ndarray): The perspective transformation matrix.
            convert_code (int): OpenCV color conversion code. Default is cv2.COLOR_RGBA2BGR.
        Returns:
            np.ndarray: The formatted image.
        """
        frame = cv2.cvtColor(frame, convert_code)
        
        if matrix is None:
            return frame

        height, width = frame.shape[:2]
        warped_frame = cv2.warpPerspective(frame, matrix, (width, height))
        return warped_frame
