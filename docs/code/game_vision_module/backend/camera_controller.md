# Camera controller

## Overview
To interface with a camera connected to a raspberry the picamera2 was used. The Camera controller serves as an encapsulation of this library. The camera logic is a fundamental part of the project. It's crucial to be able to capture camera frames for image processing reasons.

The class is singleton to prevent multiple classes trying to interface with the camera at the same time.

---

## Initialization
| Parameter             | Type             | Description                                                                            |
| --------------------- | ---------------- | -------------------------------------------------------------------------------------- |
| `resolution`          | `tuple[int,int]` |  Resolution of the camera as (width, height). Defaults to (640, 480).                  |
| `bitrate`             | `int`            |  Bitrate used for H.264 video encoding. Higher values improve quality at the cost of size.|
| `output_dir`          | `str`            |  Directory where captured images and videos are saved. Created automatically if missing.  |
| `verbose`             | `bool`           |  When False, suppresses libcamera logging output. When True, enables verbose logging.    |

---

## Methods

### **Public**

**`take_picture(self, file_name: str)`**:

Captures and saves a still image as a .jpg file.
- **Parameters**:
    - file_name: Name of the image file to be saved (including .jpg extension).

**`record_video(self, duration_seconds: int, file_name: str)`**:

Records a video for a fixed duration and saves it as an .mp4 file.
- **Parameters**:
    - duration_seconds: Length of the video recording in seconds.
    - file_name: Name of the video file to be saved (including .mp4 extension).

**`generate_frame(self) -> np.ndarray`**:

Captures a single frame from the camera.
- **Returns**:
    - A NumPy array containing the captured frame in XRGB8888 format.

**`start(self)`**:

Starts the camera stream. Required when capturing frames continuously using generate_frame().

**`stop(self)`**:

Stops the camera stream and releases camera resources.

---

## Usage example

```python
from camera.camera_controller import CameraController

camera = CameraController(
    resolution=(1280, 720),
    bitrate=12000000,
    output_dir="camera_output",
    verbose=False
)

camera.take_picture("test_image.jpg")
```