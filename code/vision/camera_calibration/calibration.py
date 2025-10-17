# Author: Melvin Moes
# Date: 2025-10-16
# Description: Calibrate a camera using chessboard images and save the parameters.
# To use this program to calibrate a camera first take multiple picture of the chessboard pattern from different angles and positions, and store these in the images folder

import glob
import os
import cv2
import numpy as np

BOARD_SIZE = (6, 9) # Rows, Columns
RESOLUTION = (1980, 1080)

def findCorners(imagePath, criteria, boardSize, debug = False) -> np.ndarray:
    image = cv2.imread(imagePath)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    cornersFound, cornersMat = cv2.findChessboardCorners(gray, boardSize, None)

    if cornersFound:
        print(f"Chessboard corners found in {imagePath}")
        cornersSubPix = cv2.cornerSubPix(gray, cornersMat, (11, 11), (-1, -1), criteria)

        if debug:
            cv2.drawChessboardCorners(image, boardSize, cornersSubPix, cornersFound)
            cv2.imshow('img', image)
            cv2.waitKey(500)

        return cornersSubPix

    return None

def calibrate():
    # Read image
    script_dir = os.path.dirname(os.path.abspath(__file__))
    imageDir = os.path.join(script_dir, 'images')
    imagePaths = glob.glob(os.path.join(imageDir, '*.jpg'))
    print(f"Found {len(imagePaths)} images in {imageDir}")


    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

    worldPointsCurrent = np.zeros((BOARD_SIZE[0] * BOARD_SIZE[1], 3), np.float32)
    worldPointsCurrent[:, :2] = np.mgrid[0:BOARD_SIZE[0], 0:BOARD_SIZE[1]].T.reshape(-1, 2)
    worldPoints = []
    imagePoints = []

    for imagePath in imagePaths:
        imagePt = findCorners(imagePath, criteria, BOARD_SIZE, debug = True)
        if imagePt is not None:
            worldPoints.append(worldPointsCurrent)
            imagePoints.append(imagePt)

    cv2.destroyAllWindows()

    # Calibrate
    repError, cameraMatrix, distCoeffs, rvecs, tvecs = cv2.calibrateCamera(
        worldPoints, imagePoints, RESOLUTION, None, None)
    print("Camera Matrix: \n", cameraMatrix)
    print("Reprojection Error: ", repError)

    # Save calibration parameters
    np.savez(
        file=os.path.join(imageDir, 'camera_calibration_parameters.npz'), 
        cameraMatrix=cameraMatrix, 
        distCoeffs=distCoeffs, 
        repError=repError, 
        rvecs=rvecs, 
        tvecs=tvecs
        )


if __name__ == "__main__":
    calibrate()