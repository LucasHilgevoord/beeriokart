import time
import can
import struct
import threading
from models.game_objects.player import Player
from utils.types import CanBusSendMessage, CanBusRecvMessage
from enum import IntEnum

## documents used in this file: 
##  https://python-can.readthedocs.io/en/stable/index.html
##  https://docs.python.org/3/library/struct.html
##  https://docs.python.org/3/library/threading.html#threading.Event.wait


class MessageType(IntEnum):
    CONNECT = 1
    CONTROLS = 2


class CanBus:
    def __init__(self):
        self.bus = can.ThreadSafeBus(interface='socketcan', channel='can0')
        self.send_fmt = '<i??'
        self.recv_fmt = '<i?'
        self.last_timestamp = None

        self.stop_event = threading.Event()
        self.start_event = threading.Event()
        self.start_event.set()


    def pause(self):
        self.start_event.clear()


    def stop(self):
        self.stop_event.set()
        self.bus.shutdown()


    def resume(self):
        self.start_event.set()



    def connect(self) -> bool:
        if not self.send(MessageType.CONNECT):
            print("Failed to connect with canbus module")
            return False
        
        # TODO: Add waiting for ACK message
        
        print("Connected")
        return True
    

    def receive_message(self):
        #TODO: This should be expanded so it can handle different message types
        
        while not self.stop_event.is_set():

            if not self.start_event.is_set():
                time.sleep(0.1)
                continue


            received_msg = self.bus.recv()
            msg = CanBusRecvMessage(player_id=None, item_btn=None)

            if not received_msg:
                return None

            self.recv_len = struct.calcsize(self.recv_fmt)
            msg.player_id, msg.item_btn = struct.unpack(self.recv_fmt, received_msg.data[:self.recv_len])

            # TODO: Add handling for when the player presses the item_button, that it triggers the item use

            print(f"playerid: {msg.player_id}, ItemBtn: {msg.item_btn}")
            return msg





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
            print("Message NOT sent")
            return False
        

    def send_controls(self, player: Player) -> bool:
        return self.send(MessageType.CONTROLS, player.id, player.kart.is_force_stop, player.kart.is_boosting)
