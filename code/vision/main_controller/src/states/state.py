from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from controllers.game_controller import GameController

class State(ABC):
    @abstractmethod
    def on_enter(self, controller: "GameController"):
        pass

    @abstractmethod
    def on_exit(self, controller: "GameController"):
        pass

    @abstractmethod
    def handle(self, message, data):
        print("Handle not implemented in state")
        pass

    @abstractmethod
    async def update(self, controller: "GameController"):
        pass