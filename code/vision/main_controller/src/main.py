from controllers.camera_controller import CameraController
from controllers.video_streaming import VideoStreaming
from image_processing.kart_detector import KartDetector
import threading
import time

camera = CameraController(resolution=(1280, 720))
stream = VideoStreaming(resolution=(1280, 720))
streamThread = threading.Thread(target=stream.start_streaming)
streamThread.start()
detector = KartDetector();
camera.start()

# Debug loop
while True:
    frame = camera.generate_frame()
    if frame is None:
        continue
    karts = detector.detect_karts(frame)

    print(f"Detected {len(karts)} karts")
    print(karts)

    time.sleep(0.01)

streamThread.join()