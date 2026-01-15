import time
import can
import struct
import threading
from models.game_objects.player import Player
from utils.types import CanBusSendMessage, CanBusRecvMessage
from enum import IntEnum
from queue import Queue


## documents used in this file: 
##  https://python-can.readthedocs.io/en/stable/index.html
##  https://docs.python.org/3/library/struct.html
##  https://docs.python.org/3/library/threading.html#threading.Event.wait


class MessageType(IntEnum):
    CONNECT = 1
    CONTROLS = 2


class CanBus:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(CanBus, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        self.bus = can.ThreadSafeBus(interface='socketcan', channel='can0')
        self.send_fmt = '<i??'
        self.recv_fmt = '<i?'
        self.last_timestamp = None

        self.stop_event = threading.Event()
        self.start_event = threading.Event()
        self.start()
        self.last_recv_state = {}


    def pause(self):
        self.start_event.clear()


    def stop(self):
        self.stop_event.set()
        self.bus.shutdown()


    def start(self):
        self.start_event.set()



    def connect(self) -> bool:
        if not self.send(MessageType.CONNECT):
            print("Failed to connect with canbus module")
            return False
        
        # TODO: Add waiting for ACK message
        
        print("Connected")
        return True
    

    def receive_message(self, q: Queue):
        #TODO: This should be expanded so it can handle different message types
        while not self.stop_event.is_set():
            if not self.start_event.is_set():
                time.sleep(0.1)
                continue

            received_msg = self.bus.recv(timeout=0.1)  # set a small timeout
            if not received_msg:
                continue

            self.recv_len = struct.calcsize(self.recv_fmt)
            player_id, item_btn = struct.unpack(self.recv_fmt, received_msg.data[:self.recv_len])

            # Only process if the state changed
            if self.last_recv_state.get(player_id) != item_btn:
                self.last_recv_state[player_id] = item_btn
                # TODO: CHANGE THIS TO A DATA TYPE?
                q.put((player_id, item_btn))
                print(f"playerid: {player_id}, ItemBtn: {item_btn}")


    def send(self, msg_type: MessageType, *values) -> bool:
        # TODO: We should add a ACK
        # Convert to bytes
        data = [int(msg_type) & 0xFF]
        for value in values:
            data.append(int(value) & 0xFF)

        data_bytes = bytearray(data)
        msg = can.Message(
            data=data_bytes,
            is_extended_id=False,
        )

        try:
            self.bus.send(msg)
            print(f"Sent: {list(data_bytes)}")
            return True
        except can.CanError:
            print("[CanBus] Can error was raised - Message couldn't be sent.")
            return False
        

    def send_controls(self, player: Player) -> bool:
        return self.send(MessageType.CONTROLS, player.id, player.kart.is_force_stop, player.kart.is_boosting, player.kart.is_slowed)
