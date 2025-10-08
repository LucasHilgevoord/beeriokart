# from communication.canbus import CanBus
# import time


# can_bus = CanBus()

# try:
#     while True:
#         can_bus.sendMessage()
#         can_bus.receiveMessage()
#         time.sleep(1)  # adjust your loop delay as needed
# except KeyboardInterrupt:
#     print("\nCtrl+C detected, shutting down CAN bus...")
#     can_bus.bus.shutdown()
#     print("CAN bus shutdown complete.")
from controllers.game_controller import GameController
game = GameController()
# game.testLoop()
game.run()



# from utils.constants import KNOWN_CLIENTS
# from communication.socket import Socket
# s = Socket()
# s.run()

# while True:
#     print(".")
#     time.sleep(1)
#     print(s.is_client_connected(KNOWN_CLIENTS[0]))