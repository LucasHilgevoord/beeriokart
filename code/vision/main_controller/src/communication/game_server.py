import datetime
import threading
import socketio
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from utils.types import ServerMessage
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
        async def connect(sid, environ):
            print(f"Client connected: {sid}")

        @self._sio.event
        async def disconnect(sid):
            print(f"Client disconnected: {sid}")
            for name, client_sid in list(self._clients.items()):
                if client_sid == sid:
                    del self._clients[name]
                    print(f"Client {name} disconnected")

        @self._sio.event
        async def message(sid, data):
            print(f"Message from {sid}: {data}")
            await self._sio.emit("response", {"echo": data}, to=sid)

        @self._sio.event
        async def register(sid, data):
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
    async def send_message_to_client(self, client_name, data):
        sid = self._clients.get(client_name)
        if not sid:
            print(f"Client {client_name} not connected")
            return
        await self._sio.emit("message", data, to=sid)


    def is_client_connected(self, client_name):
        return client_name in self._clients
    #endregion
    #region video stream
    def push_frame(self, frame: np.ndarray):
        if self.enable_debug_stream:
            with self._frame_lock:
                self._frame = frame

    def _generate_frames(self):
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
        def start():
            if self.enable_debug_stream:
                uvicorn.run(self._app, host=self.host, port=self.port)
            else:
                uvicorn.run(self._app_sio, host=self.host, port=self.port)


        threading.Thread(target=start).start()
