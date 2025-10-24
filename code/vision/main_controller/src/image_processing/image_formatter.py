import cv2

class ImageFormatter:
    def format_perspective_circuit_image(self, frame, matrix, convert_code=cv2.COLOR_RGBA2BGR):
        frame = cv2.cvtColor(frame, convert_code)
        
        if matrix is None:
            return frame

        height, width = frame.shape[:2]
        warped_frame = cv2.warpPerspective(frame, matrix, (width, height))
        return warped_frame
