import glob
import os

import cv2
import numpy as np

RESOLUTION = (640, 480)
def applyMatrix():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    imageDir = os.path.join(script_dir, 'images')
    paramsPath = os.path.join(imageDir, 'camera_calibration_parameters.npz')

    if not os.path.exists(paramsPath):
        print("Calibration parameters not found. Please run calibrate() first.")
        return

    data = np.load(paramsPath)
    cameraMatrix = data['cameraMatrix']
    distCoeffs = data['distCoeffs']

    print("Loaded calibration parameters.")
    print("Camera Matrix:\n", cameraMatrix)
    print("Distortion Coefficients:\n", distCoeffs)

    imagePaths = glob.glob(os.path.join(imageDir, '*.jpg'))
    if len(imagePaths) == 0:
        print("No images found to test undistortion.")
        return

    for imagePath in imagePaths:
        img = cv2.imread(imagePath)
        h, w = img.shape[:2]

        newCameraMatrix, roi = cv2.getOptimalNewCameraMatrix(cameraMatrix, distCoeffs, (w, h), 1, (w, h))
        undistorted = cv2.undistort(img, cameraMatrix, distCoeffs, None, newCameraMatrix)

        # Crop the result
        x, y, w, h = roi
        undistorted = undistorted[y:y + h, x:x + w]

        combined = np.hstack((cv2.resize(img, RESOLUTION), cv2.resize(undistorted, RESOLUTION)))
        cv2.imshow("Original (left) vs Undistorted (right)", combined)
        cv2.waitKey(0)

    cv2.destroyAllWindows()

if __name__ == "__main__":
    applyMatrix()