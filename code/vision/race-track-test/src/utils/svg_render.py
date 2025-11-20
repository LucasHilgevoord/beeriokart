from svglib.svglib import svg2rlg
from reportlab.graphics import renderPM
from reportlab.graphics.shapes import Drawing

from utils.types import Vector2D


def svg_to_png(svg_path, canvas_width, canvas_height) -> bytes:
    drawing = svg2rlg(svg_path)
    orig_width = drawing.width
    orig_height = drawing.height

    # Compute scale to preserve aspect ratio
    scale = min(canvas_width / orig_width, canvas_height / orig_height)
    new_width = orig_width * scale
    new_height = orig_height * scale

    # Centering offsets
    offset_x = (canvas_width - new_width) / 2
    offset_y = (canvas_height - new_height) / 2
    container = Drawing(canvas_width, canvas_height)

    drawing.scale(scale, scale)
    drawing.translate(offset_x / scale, offset_y / scale)
    container.add(drawing)

    # Export to PNG bytes
    png_data = renderPM.drawToString(container, fmt="PNG")
    return png_data
