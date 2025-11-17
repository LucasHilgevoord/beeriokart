import os
import threading
import asyncio
from controllers.game_controller import GameController

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
game = GameController(BASE_DIR)
def run_game():
    asyncio.run(game.run())
threading.Thread(target=run_game).start()