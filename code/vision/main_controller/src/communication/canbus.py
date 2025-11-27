import can
import struct

from utils.types import CanBusSendMessage, CanBusRecvMessage

## documents used in this file: 
##  https://python-can.readthedocs.io/en/stable/index.html
##  https://docs.python.org/3/library/struct.html


class CanBus:
    def __init__(self):
        self.bus = can.interface.Bus(interface='socketcan', channel='can0', bitrate=500000)
        self.send_fmt = '<i??'
        self.recv_fmt = '<i?'
        self.last_timestamp = None


    def receive_message(self):
        received_msg = self.bus.recv()
        msg = CanBusRecvMessage(player_id=None, item_btn=None)

        if not received_msg:
            return None

        self.recv_len = struct.calcsize(self.recv_fmt)

        msg.player_id, msg.item_btn = struct.unpack(self.recv_fmt, received_msg.data[:self.recv_len])

        print(f"playerid: {msg.player_id}, ItemBtn: {msg.item_btn}")
        return msg


    def send_message(self, player_id, force_stop, boost_active):
        self.message = CanBusSendMessage(player_id=1, force_stop=False, boost_active=True)

        self.msg = can.Message(
            arbitration_id=50,
            data = struct.pack(self.send_fmt, self.message.player_id, self.message.force_stop, self.message.boostActive),
            is_extended_id=False
        )

        try:
            self.bus.send(self.msg)
            print(f"Message sent on {self.bus.channel_info}")
        except can.CanError:
            print("Message NOT sent")
