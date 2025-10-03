from controllers.game_controller import GameController
game = GameController()
# game.testLoop()
game.run()

# from utils.constants import KNOWN_CLIENTS
# import time
# from communication.socket import Socket
# s = Socket()
# s.run()

# while True:
#     print(".")
#     time.sleep(1)
#     print(s.is_client_connected(KNOWN_CLIENTS[0]))