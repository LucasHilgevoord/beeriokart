# Kart Detecting

## Overview
For the beerio kart project detecting of karts was necessary. Color detection was used as we had control over the look of the kart. Using color has the following benefits: low computation cost, able to detect players seperately and low complexity. The `KartDetector` class uses a Kalman filter to smooth it's results allowing for good measurement error handling. 

`Tip: Using a LED to match the color to be detected is highly effective in improving detection results`

## Constructor parameters
| Parameter                  | Type               | Default                   | Description                      |
| -------------------------- | ------------------ | ------------------------- | -------------------------------- |
| **`color_ranges`**         | `List[ColorRange]` | `None` (must be provided) | List of HSV color ranges used to detect karts. |
| **`max_dist`**             | `int`              | `500`                     | Maximum allowed distance to associate a detected kart with its previous position. |
| **`minimum_contour_area`** | `int`              | `25`                      | Minimum size a color detection can be for a valid detection. |


## Methods

### **Public**
**`detect_karts(frame: np.ndarray, debug_mode: bool = False) -> tuple[np.ndarray, list[Kart]]`**:

Detects a list of karts in a camera frame.

- **Parameters**:
    - frame: Takes a BGR camera frame to detect karts within.
    - debug_mode: Optional boolean to enable debug_mode which enables returning a frame with measurements results drawn which can be used to display for debug purposes.
- **Returns**: 
    - A Tuple consisting of the frame and a list of detected karts.
---

### **Private**
**`_create_kalman() -> cv2.KalmanFilter`**

Initializes a Kalman filter configured to track position (x, y) and velocity (vx, vy).

- **Returns**:
    - An OpenCV Kalman Filter object.

**`_kalman_update(measurement: Vector2D | None, player_id: int) -> Vector2D | None`**:

Calculates a smoothed value by applying a kalman filter. Reduces noise and acts as measurement error correction.

- **Parameters**:
    - center_point: The raw detection point from the current frame or None when no detection is available.
    - player_id: The id of the player.
- **Returns**:
    - The filtered or predicted kart position as Vector2D, or None if the filter is not yet initialized. Responsible for predicting and correcting kart positions. Smooths noisy detections using a Kalman filter.
---

**`_detect_color(frame: np.ndarray, upper_color: np.ndarray, lower_color: np.ndarray) -> np.ndarray`**:
Converts a given frame to HSV and applies a threshold to isolate pixels matching a desired color.

- **Parameters**:
    - frame: The input BGR image to process.
    - upper_color: HSV color range upper boundary.
    - lower_color: HSV color range lower boundary.
- **Returns**: 
    - A binary mask image where white pixels indicate detected color regions.
---

**`_detect_biggest_blob(mask_frame: np.ndarray) -> Vector2D | None`**:

Extracts contours from the binary mask and selects the largest valid blob.

- **Parameters**:
    - mask_frame: Binary mask image resulting from thresholding.
- **Returns**: 
    - The center position (Vector2D) of the largest detected blob, or None if no valid blob is found.
---

**`_is_valid_position(point: Vector2D | None, player_id: int) -> bool`**:

Validates whether the new position is realistic compared to the previous one.

- **Parameters**:
    - point: The updated kart center position to check.
    - player_id: the id of the player.
- **Returns**: 
    - True when the movement is within a reasonable range.
    - False if detection is missing or movement is unrealistically large.
---

**`_draw_karts(frame: np.ndarray, karts: list[Kart], size: int = 25) -> np.ndarray`**:
Draws bounding rectangles and text labels around detected karts.

- **Parameters**:
    - frame: The frame to draw onto.
    - karts: List of detected Kart objects to visualize.
    - size (optional): Size of the kart to be drawn on frame.

- **Returns**: 
    - The frame with debug visuals.

## Usage example

```python
import cv2
from kart_detector import KartDetector

detector = KartDetector()
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Detect karts and show debug view
    output_frame, karts = detector.detect_karts(frame, debug_mode=True)

    for kart in karts:
        print(f"Kart {kart.id} at {kart.position}")

    cv2.imshow("Kart Detection", output_frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```