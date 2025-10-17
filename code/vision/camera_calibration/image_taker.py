"""
Author: Melvin
Date: 2025-10-16
Description: Capture images using OpenCV and save them to a folder.
"""

import cv2
import os
from datetime import datetime

SPACE_BAR_KEY = 32
QUIT_KEY = ord('q')

def capture_images():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    save_dir = os.path.join(script_dir, "images")
    os.makedirs(save_dir, exist_ok=True)

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not open camera.")
        return

    print("Camera started.")
    print("Press SPACE to capture an image.")
    print("Press Q to quit.")

    img_counter = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame.")
            break

        cv2.imshow("Camera", frame)
        key = cv2.waitKey(1) & 0xFF

        if key == SPACE_BAR_KEY:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S") 
            filename = f"image_{timestamp}_{img_counter:03d}.jpg"
            filepath = os.path.join(save_dir, filename)
            cv2.imwrite(filepath, frame)
            print(f"Saved: {filepath}")
            img_counter += 1
        elif key == QUIT_KEY:
            print("Exiting capture...")
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    capture_images()