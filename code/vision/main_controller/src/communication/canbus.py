import can
import struct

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
        msg = CanBusRecvMessage(playerId=None, itemBtn=None)

        if receivedMsg is not None:
            print("receivedData: ", receivedMsg.data)
            self.recvLen = struct.calcsize(self.recvFmt)

            msg.playerId, msg.itemBtn = struct.unpack(self.recvFmt, receivedMsg.data[:self.recvLen])

            print(f"playerid: {msg.playerId}, ItemBtn: {msg.itemBtn}")

            return msg

        else:
            print("No Message Received")
            return None

    def sendMessage(self):
        self.message = CanBusSendMessage(playerId=1, forceStop=False, boostActive=True)

        self.msg = can.Message(
            arbitration_id=50,
            data = struct.pack(self.sendFmt, self.message.playerId, self.message.forceStop, self.message.boostActive),
            is_extended_id=False
        )

        try:
            self.bus.send(self.msg)
            print(f"Message sent on {self.bus.channel_info}")
        except can.CanError:
            print("Message NOT sent")
