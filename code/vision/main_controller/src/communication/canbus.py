import can
import struct
import threading
import time

from utils.types import CanBusSendMessage, CanBusRecvMessage

## documents used in this file: 
##  https://python-can.readthedocs.io/en/stable/index.html
##  https://docs.python.org/3/library/struct.html

class CanBus:
    def __init__(self):
        self.bus = can.interface.Bus(interface='socketcan', channel='can0', bitrate=500000)
        self.sendFmt = '<i??'
        self.recvFmt = '<i?'


    def receiveMessage(self):
        receivedMsg = self.bus.recv()
        msg = CanBusRecvMessage(playerid=None, itembtn=None)

        if receivedMsg is not None:
            print("receivedData: ", receivedMsg.data)
            self.recvLen = struct.calcsize(self.recvFmt)

            msg.playerid, msg.itembtn = struct.unpack(self.recvFmt, receivedMsg.data[:self.recvLen])

            print(f"playerid: {msg.playerid}, ItemBtn: {msg.itembtn}")

            return msg

        else:
            print("No Message Received")
            return None

    def sendMessage(self):
        self.message = CanBusSendMessage(playerid=1, forceStop=False, boostActive=True)

        self.msg = can.Message(
            arbitration_id=50,
            data = struct.pack(self.sendFmt, self.message.playerid, self.message.forceStop, self.message.boostActive),
            is_extended_id=False
        )

        try:
            self.bus.send(self.msg)
            print(f"Message sent on {self.bus.channel_info}")
        except can.CanError:
            print("Message NOT sent")
