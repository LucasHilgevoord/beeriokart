import os
import asyncio
from controllers.game_controller import GameController

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
game = GameController(BASE_DIR)

if __name__ == "__main__":
    asyncio.run(game.run())
