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

First we get all the inside corner points of a chessboard pattern
[text](camera-calibration.md)
