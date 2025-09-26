from controllers.camera_controller import CameraController
from controllers.video_streaming import VideoStreaming
from image_processing.kart_detector import KartDetector
from image_processing.corner_detector import CornerDetector
import threading
import time
import cv2

camera = CameraController(resolution=(1280, 720))
stream = VideoStreaming(resolution=(1280, 720))
streamThread = threading.Thread(target=stream.start_streaming)
kartDetector = KartDetector()
cornerDetector = CornerDetector()

try:
    # Start camera and streaming
    camera.start()
    streamThread.start()

    while True:
        frame = camera.generate_frame()
        frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)

        if frame is None:
            time.sleep(0.01)
            continue

        circuit_frame = cornerDetector.get_circuit_frame(frame)
        stream.push_frame(circuit_frame)

        # karts = kartDetector.detect_karts(frame)
        # print(f"Detected {len(karts)} karts")
        # print(karts)

        time.sleep(0.01)
except Exception as e:
    print(f"Error occurred: {e}")
finally:
    # Always stop camera and streaming to release resources
    camera.stop()
    if streamThread.is_alive():
        streamThread.join()
    print("Camera and streaming stopped safely.")