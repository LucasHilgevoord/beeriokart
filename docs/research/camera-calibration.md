# Camera Calibration

Source: https://www.youtube.com/watch?v=H5qbRTikxI4 

Camera calibration is used to obtain the camera parameters:
There are two types of parameters:

- Intrinsics
    - Focal length (f)
    - Principal point (cx, cy)
    - Distortion (k1, k2, p1, p2, k3)
- Extrinsics
    - Rotation (R - 3x3 matrix) (Opencv implements a 3x1 matrix)
    - Translation (T - 3x1 matrix)

![alt text](../assets/research/camera-workings.png)

The end result should be a matrix that corrects a given image to be accurate to a world perspective.

![alt text](../assets/research/camera-calibration-matrix.png)

## How to obtain the calibration matrix

To find the calibration matrix we first need to perform cv.findChessboardCorners() on a set of images of a chessboard pattern taken with the camera you want to calibrate. It's best to take many different angles of the chessboard to get the best result. We also need to define what kind of pattern we are looking for, like 8x8 grid, 5x5 grid etc. In this example, we use 7x6 grid.
https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html

```python
import numpy as np
import cv2 as cv
import glob
 
# termination criteria
criteria = (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 30, 0.001)
 
objp = np.zeros((6*7,3), np.float32)
objp[:,:2] = np.mgrid[0:7,0:6].T.reshape(-1,2)
 
objpoints = [] # 3d point in real world space
imgpoints = [] # 2d points in image plane.
 
images = glob.glob('*.jpg')
 
for fname in images:
    img = cv.imread(fname)
    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
 
    # Find the chess board corners
    ret, corners = cv.findChessboardCorners(gray, (7,6), None)
 
    # If found, add object points, image points (after refining them)
    if ret == True:
        objpoints.append(objp)
 
        corners2 = cv.cornerSubPix(gray,corners, (11,11), (-1,-1), criteria)
        imgpoints.append(corners2)
 
        # Draw and display the corners
        cv.drawChessboardCorners(img, (7,6), corners2, ret)
        cv.imshow('img', img)
        cv.waitKey(500)
 
cv.destroyAllWindows()
```
![alt text](../assets/research/calib_pattern.jpg)


Once we have these points we can calibrate the camera by passing the points to the calibrateCamera function.
```python
ret, mtx, dist, rvecs, tvecs = cv.calibrateCamera(objpoints, imgpoints, gray.shape[::-1], None, None)
```


Using the obtained paramters we can undistort the image.
```python
img = cv.imread('left12.jpg')
h,  w = img.shape[:2]
newcameramtx, roi = cv.getOptimalNewCameraMatrix(mtx, dist, (w,h), 1, (w,h))
```