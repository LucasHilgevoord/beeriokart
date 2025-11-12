from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from controllers.game_controller import GameController

class State(ABC):
    controller: Optional["GameController"] = None

    def __init__(self, controller: "GameController" = None) -> None:
        self.controller = controller

    @abstractmethod
    def on_enter(self):
        pass

    @abstractmethod
    def on_exit(self):
        pass

    @abstractmethod
    @abstractmethod
    async def update(self):
        pass