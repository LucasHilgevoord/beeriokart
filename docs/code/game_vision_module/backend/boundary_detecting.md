
# Boundary Detecting

## Overview
The BoundaryDetector class is responsible for loading an SVG map, rasterizing it to match the game frame resolution, extracting track boundaries, and generating a binary mask used to detect when a kart goes out of bounds. 

In short the Boundary Detector is responsible for determining what pixels on the video stream are considered out of bounds. All boundary logic is encapsulated within this class so any game logic only has to call `detect_boundaries()` once for a given track and can then call `is_kart_out_of_bounds()` whenever needed.

It also provides optional visualization tools for debugging.

## Constructor parameters
| Parameter        | Type  | Description                                                                  |
| ---------------- | ----- | ---------------------------------------------------------------------------- |
| **`svg_folder`** | `str` | Path to the folder containing SVG track files used to generate boundary masks. |

---

## Methods

### **Public**

**`detect_boundaries(map_svg: str, resolution: tuple[int, int] = (1920, 1080)) -> bool`**:

Loads SVG from svg_folder/map_svg
Rasterizes it to the given resolution using CairoSVG
Converts raster into grayscale
Extracts all contours

Assumes:
    - Largest contour = playable track
    - Smallest contour = inner hole (optional)
    - Draws these contours into a binary mask

- **Parameters**:
    - map_svg: Name of the SVG file (e.g., "track1.svg").
    - resolution: Output raster size matching the frame resolution used by the camera/game.

- **Returns**:
    - True if mask was successfully generated
    - False if SVG is missing or no contours were found

**`draw_boundaries(frame: np.ndarray) -> np.ndarray`**:

Overlays the computed boundary mask on a frame for visualization/debugging. 

- **Parameters**:
    - frame: The input frame onto which the boundaries will be drawn.

- **Returns**:
    - A frame with the boundaries drawn on.

**`is_kart_out_of_bounds(kart_position: Vector2D) -> bool`**
Determines whether a kart is currently outside the playable track area. 
By checking if the position of the kart is within the known track positions

- **Parameters**:
    - kart_position: The current x,y position of the kart

- **Returns**:
    - If the kart is out of bounds.

