# Used for debugging can be completely overhauled if needed
from flask import Flask, Response
import threading
import logging
from controllers.camera_controller import CameraController
import cv2

class VideoStreaming:
    def __init__(self, camera: CameraController, host='0.0.0.0', port=5000):
        """
        Initializes the streaming server with the given camera and ArUco detection components.

        Args:
            camera (CameraController): The camera object to capture images.
            host (str): The host address for the server. Defaults to '0.0.0.0'.
            port (int): The port for the server. Defaults to 5000.
        """
        self.__camera = camera
        self.__host = host
        self.__port = port
        self.__app = Flask(__name__)

    def start_streaming(self):
        """Start a stream to a webserver to allow monitoring of camera output"""

        def generate_frames():
            """Generate frames to be sent to to the hosted webserver"""
            try:
                self.__camera.start()
                while True:
                    frame = self.__camera.generate_frame()
                    if frame is None:
                        continue
                    success, buffer = cv2.imencode('.jpg', frame)
                    if not success:
                        logging.error("Failed to encode frame")
                        continue
                    yield (b'--frame\r\n'
                        b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            except Exception as e:
                logging.error("Error generating frames: %s", e)
            finally:
                self.__camera.stop()

        @self.__app.route('/')
        def video_feed():
            print("Starting video feed")
            return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

        def run_flask():
            self.__app.run(host=self.__host, port=self.__port, debug=False, use_reloader=False)

        threading.Thread(target=run_flask).start()
