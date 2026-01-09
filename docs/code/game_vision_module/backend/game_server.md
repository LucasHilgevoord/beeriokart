# Game Server

## Overview
For the Beerio Kart project, communication with the frontend is handled using Socket.IO. The `GameServer` class acts as the central logic layer for this communication. 
It uses a singleton pattern, ensuring that only one server instance exists at any time. It also provides an optional debug stream: when enabled, calling the `pushFrame()` function exposes camera frames through a simple HTTP endpoint. This allows developers to view the live camera output during debugging.

`Note that the video endpoint is only available in debug mode and should never be used in production, as the Raspberry Pi requires as much computational headroom as possible.`

---

## Initialization
| Parameter             | Type         | Description                                                                            |
| --------------------- | ------------ | -------------------------------------------------------------------------------------- |
| `host`                | `str`        | The network interface to bind the server to. Defaults to `"0.0.0.0"` (all interfaces). |
| `port`                | `int`        | Socket.IO and (optionally) HTTP server port.                                           |
| `video_resolution`    | `(int, int)` | Width × height for debug video frames.                                                 |
| `enable_debug_stream` | `bool`       | When `True`, enables FastAPI and the `/video` debug endpoint.                          |

---

## Socket.IO Events
A client can communicate with the server through a couple of exposed events:

- `connect(sid, environ)`:  

    Triggered when a new client connects. This event prints the Id of the client only used for logging.

- `disconnect(sid)`: 

    Triggered when a client disconnects. If the client was registered under a name, it is removed from the internal client registry.

- `message(sid, data)`: 

    Simple echo endpoint used mostly for testing.

- `register(sid, data)`: 

    Registers a client by name so that the server can target messages to it.

    Expected input data:
    ```json
    {
        "name": "Placeholder"
    }
    ```

---

## Debug Stream endpoint
When `enable_debug_stream=True`, the following HTTP endpoint becomes available:

**GET /video**

Returns a multipart MJPEG video stream.
If no frame has been pushed yet, a green placeholder frame is shown.
This endpoint should not be active in production environments.

---

## Methods

### **Public**

**`async send_message_to_client(client_name: str, data: dict)`**:

Sends a Socket.IO message to a specific registered client.

- **Parameters**:
    - client_name: The name used during registration.
    - data: Any JSON-serializable payload.


**`is_client_connected(client_name: str) -> bool`**:

- **Parameters**:
    - client_name: The name used during registration.
- **Returns**:
    - if the client is currently registered and connected.

**`push_frame(frame: np.ndarray)`**:

When debug streaming is enabled, this updates the frame buffer served at /video.
The method is thread-safe and intended to be called by whatever system handles camera input.

- **Parameters**:
    - frame: A numpy array containing a video frame.


**`run()`**:

Starts the Socket.IO server (and FastAPI app, if debug streaming is enabled) in a separate thread.

### **Private**

**`_generate_frames()`**:

This function is called by the Debug Stream endpoint

- Reads the latest pushed frame (thread-safe).
- Encodes it as JPEG.
- Yields it as an MJPEG frame chunk.

This serves as the logic to display which ever frame was last pushed through the `push_frame` method.