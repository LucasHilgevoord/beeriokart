# Corner Detecting

## Overview
To ensure we know the exact location of a kart on the track we need to make sure we only detect karts within the track. By displaying aruco markers in the frontend on the corners of the view we can extract the exact coordinates.

The CornerDetector class is responsible for detecting ArUco markers that define the four corners of a racing circuit. Once detected, it can:

- Generate a binary mask isolating the circuit area.
- Produce a perspective transform to warp the circuit into a top-down rectangle.

This class relies on OpenCV's aruco module and expects marker IDs 0 to 3, corresponding to the circuit corners.

---

## Constructor parameters
| Parameter    | Type  | Default                     | Description                                               |
| ------------ | ----- | --------------------------- | --------------------------------------------------------- |
| `dictionary` | `int` | `aruco.DICT_ARUCO_ORIGINAL` | Specifies the ArUco dictionary used for marker detection. |

---

## Methods

### **Public**

**`detect_aruco_markers(controller: GameController)`**:
Blocking function that continuously reads frames until all four corner markers are detected.
Once detection succeeds, sets the controller’s perspective transform matrix and pushes the warped frame to the debug stream.

- **Parameters**:
    - controller: The GameController instance responsible for providing camera frames and storing the resulting perspective transform.

- **Returns**:
    - np.ndarray: The frame with only the rectangular circuit area visible (masked with the binary mask).
    - np.ndarray: A binary mask (0 = outside, 255 = inside) representing the approximated circuit region.

    
### **Private**

**`_get_circuit_perspective(frame: np.ndarray) → tuple[np.ndarray, np.ndarray]`**:
Computes the perspective-corrected view of the circuit using the detected Aruco corner markers.

- **Parameters**:
    - frame: The input frame to use for corner detection and perspective warping.

- **Returns**:
    - np.ndarray: The warped frame.
    - np.ndarray: The 3×3 perspective transform matrix. If corner detection fails, the matrix is None.

**`_detect_corners(frame: np.ndarray) → list[Corner]`**:
Detects Aruco markers in the given frame and extracts the corresponding circuit corner positions.

- **Parameters**:
- **Returns**:
    - list[Corner]: A list of detected corner objects. Only marker IDs 0–3 are considered valid. 
                    Each Corner contains an ID and a 2D position on the image.