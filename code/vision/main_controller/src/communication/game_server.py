import datetime
import threading
import socketio
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import uvicorn
import numpy as np
import cv2

from utils.constants import ServerMessages

class GameServer:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(GameServer, cls).__new__(cls)
        return cls._instance

    def __init__(self, host="0.0.0.0", port=5000, video_resolution=(1280, 720), enable_debug_stream=False):
        """
        Initializes the Singleton GameServer with Socket.IO communication and optional debug video streaming.
        Args:
            host (str): The host IP address to bind the server to. Defaults to 0.0.0.0"
            port (int): The port number for the server. Defaults to 5000.
            video_resolution (tuple): The resolution (width, height) for the debug video stream.
            enable_debug_stream (bool): If True, enables the debug video streaming endpoint.
        """
        if hasattr(self, "_initialized") and self._initialized:
            return
        self._initialized = True
        self.enable_debug_stream = enable_debug_stream

        self.host = host
        self.port = port
        self.video_resolution = video_resolution

        #region Socket.IO setup
        self._sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")
        
        self._clients = {}
        
        if self.enable_debug_stream:
            self._app = FastAPI()
            self._app_sio = socketio.ASGIApp(self._sio, self._app)
            self._app.mount("/socket.io", self._app_sio)
        else:
            # socket-only server
            self._app = None
            self._app_sio = socketio.ASGIApp(self._sio)

        #region Socket.IO events
        @self._sio.event
        async def connect(sid, environ: dict):
            print(f"Client connected: {sid}")

        @self._sio.event
        async def disconnect(sid: int):
            print(f"Client disconnected: {sid}")
            for name, client_sid in list(self._clients.items()):
                if client_sid == sid:
                    del self._clients[name]
                    print(f"Client {name} disconnected")

        @self._sio.event
        async def message(sid: int, data: dict):
            print(f"Message from {sid}: {data}")
            await self._sio.emit("response", {"echo": data}, to=sid)

        @self._sio.event
        async def register(sid: int, data: dict):
            client_name = data.get("name")
            if client_name:
                self._clients[client_name] = sid
                print(f"Registered {sid} as client {client_name}")
                
                connected_msg = {
                    "event": ServerMessages.socketStatus,
                    "payload": {
                        "type": "info",
                        "message": "connected to Socket.IO",
                        "timestamp": int(datetime.datetime.now().timestamp() * 1000),
                    }
                }
                await message(sid, connected_msg)
        #endregion

        #endregion
        #region Video streaming setup
        if self.enable_debug_stream:
            self._frame = None
            self._frame_lock = threading.Lock()

            @self._app.get("/video")
            def video_feed():
                return StreamingResponse(self._generate_frames(), media_type="multipart/x-mixed-replace; boundary=frame")
        #endregion

    #region socket functions
    async def send_message_to_client(self, client_name: str, data: dict):
        """
        Sends a message to a specific connected client.
        Args:
            client_name (str): The name of the client to send the message to.
            data (dict): The message data to send.
        """
        sid = self._clients.get(client_name)
        if not sid:
            print(f"Client {client_name} not connected")
            return
        await self._sio.emit("message", data, to=sid)


    def is_client_connected(self, client_name: str):
        """
        Checks if a client with the given name is connected.
        Args:
            client_name (str): The name of the client to check.
        Returns:
            bool: True if the client is connected, False otherwise.
        """
        return client_name in self._clients
    #endregion
    #region video stream
    def push_frame(self, frame: np.ndarray):
        """
        Pushes a new video frame to be served in the debug video stream. (Debug mode only)
        Args:
            frame (np.ndarray): The video frame to push.
        """
        if self.enable_debug_stream:
            with self._frame_lock:
                self._frame = frame

    def _generate_frames(self):
        """ Generator method that yields video frames in MJPEG format for streaming. """
        while True:
            with self._frame_lock:
                frame = self._frame
            if frame is None:
                frame = np.full((self.video_resolution[1], self.video_resolution[0], 3), (0, 255, 0), dtype=np.uint8)
            success, buffer = cv2.imencode(".jpg", frame)
            if not success:
                continue
            yield (b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n")
    #endregion

    def run(self):
        """ Starts the GameServer, including the Socket.IO server and optional debug video stream. """
        def start():
            if self.enable_debug_stream:
                uvicorn.run(self._app, host=self.host, port=self.port)
            else:
                uvicorn.run(self._app_sio, host=self.host, port=self.port)


        threading.Thread(target=start).start()
