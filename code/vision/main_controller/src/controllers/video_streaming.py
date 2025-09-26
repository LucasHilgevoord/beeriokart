# Used for debugging can be completely overhauled if needed
from flask import Flask, Response
import logging
from controllers.camera_controller import CameraController
import cv2
import numpy as np
import threading

class VideoStreaming:
    def __new__(cls, *args, **kwargs):
        if not hasattr(cls, 'instance'):
            cls.instance = super(VideoStreaming, cls).__new__(cls)
        return cls.instance


    def __init__(self, host='0.0.0.0', port=5000, resolution=(1280, 720)):
        """
        Initializes the streaming server with the given camera and ArUco detection components.

        Args:
            host (str): The host address for the server. Defaults to '0.0.0.0'.
            port (int): The port for the server. Defaults to 5000.
            resolution (int, int): The resolution for the video stream. Defaults to (1280, 720).
        """
        self.__host = host
        self.__port = port
        self.__app = Flask(__name__)
        self.__frame = None
        self.__resolution = resolution
        self.__thread_lock = threading.Lock()

    def push_frame(self, frame: np.ndarray):
        """Push a new frame to be streamed"""
        with self.__thread_lock:
            self.__frame = frame

    def start_streaming(self):
        """Start a stream to a webserver to allow monitoring of camera output. Blocking function"""

        def _generate_frames():
            """Generate frames to be sent to to the hosted webserver"""
            try:
                while True:
                    with self.__thread_lock:
                        frame = self.__frame
                    if frame is None:
                        frame = np.full((self.__resolution[1], self.__resolution[0], 3), (0, 255, 0), dtype=np.uint8)
                    success, buffer = cv2.imencode('.jpg', frame)
                    if not success:
                        logging.error("Failed to encode frame")
                        continue
                    yield (b'--frame\r\n'
                        b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            except Exception as e:
                logging.error("Error generating frames: %s", e)

        @self.__app.route('/')
        def video_feed():
            print("Starting video feed")
            return Response(_generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

        self.__app.run(host=self.__host, port=self.__port, debug=False, use_reloader=False)