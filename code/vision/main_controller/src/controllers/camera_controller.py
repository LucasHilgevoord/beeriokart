import threading
import time
import os
from picamera2 import Picamera2
from picamera2.encoders import H264Encoder
from picamera2.outputs import FfmpegOutput
from numpy import ndarray

class CameraController:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(CameraController, cls).__new__(cls)
        return cls._instance

    def __init__(self, resolution=(640, 480), bitrate=10000, output_dir='camera_output', verbose=False):
        """
        Initializes the camera with the specified resolution.

        Args:
            resolution (tuple): A tuple specifying the resolution of the camera as (width, height). 
            Defaults to (640, 480).
        """
        if not verbose:
            os.environ["LIBCAMERA_LOG_LEVELS"] = "3"

        print("Creating Camera Object")
        self.__picam2 = None
        self.__bitrate = bitrate
        self.__output_dir = output_dir
        self.__resolution = resolution
        self.__picam2 = Picamera2()
        self.__picam2.configure(self.__picam2.create_preview_configuration(
            main={"format": 'XRGB8888', "size": self.__resolution}
        ))
        
        os.makedirs(self.__output_dir, exist_ok=True)

    def take_picture(self, file_name: str):
        """
        Starts the camera, captures the image, and then stops the camera.

        Args:
            file_name (str): The name of the .jpg file created.
        """
        camera_config = self.__picam2.create_still_configuration()
        self.__picam2.configure(camera_config)

        self.__picam2.start()

        output_file = os.path.join(self.__output_dir, file_name)
        self.__picam2.capture_file(output_file)
        print(f"Picture saved as {output_file}")

        self.__picam2.stop()

    def record_video(self, duration_seconds: int, file_name: str):
        """
        Starts the camera and records a video with a specified duration and saves it as an .mp4 file. 
        Then stops the camera.

        Args:
            duration_seconds (int): The duration of the video in seconds.
            file_name (str): The name of the .mp4 file created.
        """
        path = os.path.join(self.__output_dir, file_name)

        video_config = self.__picam2.create_video_configuration()
        self.__picam2.configure(video_config)

        encoder = H264Encoder(self.__bitrate)
        output = FfmpegOutput(path)

        self.__picam2.start_recording(encoder, output)
        time.sleep(duration_seconds)
        self.__picam2.stop_recording()
        print(f"Video saved as {path}")

    def generate_frame(self) -> ndarray:
        """Capture a single frame from the camera."""
        return self.__picam2.capture_array()

    def start(self):
        """Start the camera"""
        self.__picam2.start()

    def stop(self):
        """Stop the camera"""
        self.__picam2.stop()
