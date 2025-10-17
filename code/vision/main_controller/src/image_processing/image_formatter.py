import cv2
import numpy as np

class ImageFormatter:
    def format_circuit_image(self, frame, mask, convert_code=cv2.COLOR_RGBA2BGR):
        formatted_frame = cv2.cvtColor(frame, convert_code)
        masked_frame = cv2.bitwise_and(formatted_frame, formatted_frame, mask=mask)
        
        coords = cv2.findNonZero(mask)
        if coords is None:
            return np.zeros_like(formatted_frame)
        
        x, y, w, h = cv2.boundingRect(coords)
        cropped = masked_frame[y:y+h, x:x+w]

        orig_h, orig_w = formatted_frame.shape[:2]

        aspect_cropped = w / h
        aspect_orig = orig_w / orig_h

        if aspect_cropped > aspect_orig:
            new_w = orig_w
            new_h = int(orig_w / aspect_cropped)
        else:
            new_h = orig_h
            new_w = int(orig_h * aspect_cropped)

        resized = cv2.resize(cropped, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

        result = np.zeros_like(formatted_frame)

        x_offset = (orig_w - new_w) // 2
        y_offset = (orig_h - new_h) // 2

        result[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized
        
        return result
    
    def format_perspective_circuit_image(self, frame, matrix, convert_code=cv2.COLOR_RGBA2BGR):
        frame = cv2.cvtColor(frame, convert_code)
        
        if matrix is None:
            return frame

        height, width = frame.shape[:2]
        warped_frame = cv2.warpPerspective(frame, matrix, (width, height))
        return warped_frame

        


