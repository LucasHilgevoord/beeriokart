import os
import threading
import asyncio
from controllers.game_controller import GameController

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

game = GameController(BASE_DIR)
def run_game():
    asyncio.run(game.run())
threading.Thread(target=run_game).start()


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