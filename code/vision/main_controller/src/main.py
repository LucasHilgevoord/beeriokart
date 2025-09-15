from controllers.camera_controller import CameraController
from controllers.video_streaming import VideoStreaming

camera = CameraController(resolution=(1280, 720))

stream = VideoStreaming(camera=camera)
stream.start_streaming()