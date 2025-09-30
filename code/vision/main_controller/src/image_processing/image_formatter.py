import cv2

class ImageFormatter:
    def format_circuit_image(self, frame, mask, convert_code = cv2.COLOR_RGBA2BGR):
            formatted_frame = cv2.cvtColor(frame, convert_code)
            return cv2.bitwise_and(formatted_frame, formatted_frame, mask=mask)